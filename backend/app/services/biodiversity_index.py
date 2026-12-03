"""生物多样性评估领域服务：整合浮游生物、底栖生物、沉积物数据计算多样性指数。

评估按浮游调查有效材料单复核：
- 提交评估/复核通过时按有效材料单处理原整组的申请，并留存当时采用的实际网次；
- 破网缺样不能算零，有效材料单为空时不能提交或复核；
- 重新打开已办过的评估，仍能看到当时采用的实际网次和后来发现破网的证据。
"""
from __future__ import annotations

from datetime import datetime

from app.services.base import BaseModuleService
from app.services.cross_module import CrossModule
from app.services.plankton_survey import (
    broken_net_list,
    material_summary,
    resampling_needs,
    tow_label,
    valid_material_list,
)
from app.store import store


class BiodiversityIndexService(BaseModuleService):
    MODULE = "biodiversity_index"
    ENTITY = "评估记录"
    OPERATION_TERM = "提交评估"
    ACTION_HOLD = None
    LIST_FIELDS = ["评估区域", "Shannon指数", "Simpson指数", "物种丰富度", "均匀度指数", "评估人", "评估日期", "备注说明"]
    REQUIRED_FIELDS = ["评估区域", "Shannon指数", "Simpson指数"]
    STATUS_ORDER = ["待评估", "已评估", "已复核", "需重算"]
    ACTION_RULES = {"提交评估": "已评估", "复核通过": "已复核", "申请重算": "需重算"}
    NEGATIVE_ACTIONS = []
    MATERIAL_ACTIONS = {"提交评估", "复核通过"}

    def list_entries(self, *, filters=None, keyword=None, status=None, page=1, size=20):
        items, total = super().list_entries(filters=filters, keyword=keyword, status=status, page=page, size=size)
        for item in items:
            area = item.get("评估区域", "")
            plankton = [r for r in store.rows("plankton_survey") if area in r.get("调查站点", "")]
            benthos = [r for r in store.rows("benthos_survey") if area in r.get("调查站点", "")]
            sediment = [r for r in store.rows("sediment_analysis") if area in r.get("采样站点", "")]
            assessment = [r for r in store.rows("assessment_report") if area in r.get("评价海域", "")]
            item["_link_plankton"] = len(plankton)
            item["_link_benthos"] = len(benthos)
            item["_link_sediment"] = len(sediment)
            item["_link_assessment"] = len(assessment)
            item["_link_valid_material"] = len(valid_material_list(area))
            item["_link_broken_net"] = len(broken_net_list(area))
            item["_link_resample"] = len(resampling_needs(area))
            item["_input_ready"] = len(plankton) > 0 and len(benthos) > 0 and len(sediment) > 0
        return items, total

    def get_entry(self, entry_id: int):
        entry = super().get_entry(entry_id)
        if entry is None:
            return None
        detail = dict(entry)
        summary = material_summary(detail.get("评估区域", ""))
        # 当时采用的实际网次已随记录留存（采用网次/采用材料），此处补充实时证据。
        detail["有效材料单"] = summary["有效材料单"]
        detail["破网证据"] = summary["破网缺样"]
        detail["待核验网次"] = summary["待核验网次"]
        detail["需复采"] = summary["需复采"]
        detail["剩余复采数量"] = summary["剩余复采数量"]
        detail["整组状态"] = summary["整组状态"]
        return detail

    def cross_module_snapshot(self) -> dict:
        return {
            "regions": [r.get("评估区域") for r in store.rows(self.MODULE)],
            "regions_with_full_data": len([r for r in store.rows(self.MODULE)
                                           if r.get("Shannon指数") and float(str(r.get("Shannon指数", "0") or "0")) > 0]),
        }

    def _run_action(self, entry_id: int, action: str):
        if action in self.MATERIAL_ACTIONS:
            entry = store.find(self.MODULE, entry_id)
            if entry is None:
                return None, f"{self.ENTITY} {entry_id} 不存在或已归档"
            area = entry.get("评估区域", "")
            valid = valid_material_list(area)
            if not valid:
                return None, "浮游调查有效材料单为空：破网缺样不能算零，请先核验网样或安排复采"
            # 按浮游调查有效材料单接着处理原整组的申请，留存当时采用的实际网次。
            entry["采用网次"] = [tow_label(r) for r in valid]
            entry["采用材料"] = [
                {
                    "记录id": r.get("id"),
                    "网次": r.get("网次", ""),
                    "采样深度": r.get("采样深度", ""),
                    "个体计数": r.get("个体计数", ""),
                    "调查人": r.get("调查人", ""),
                }
                for r in valid
            ]
            entry["材料单时间"] = datetime.now().isoformat(timespec="seconds")
        return super()._run_action(entry_id, action)

    def run_action(self, entry_id: int, action: str):
        entry, message = super().run_action(entry_id, action)
        if entry is not None and self.ACTION_RULES.get(action) == "已复核":
            self._push_review_to_reports(entry)
        return entry, message

    def _push_review_to_reports(self, entry: dict) -> None:
        """整组复核受理后，评价报告按有效材料单接着处理原整组的申请。

        跨模块写需要独立事务：本模块的写事务只回本模块记录，
        因此复核通过后再单独提交报告状态变更。
        """
        area = entry.get("评估区域", "")
        with store.edit("assessment_report"):
            for report in store.rows("assessment_report"):
                if report.get("评价海域") == area and report.get("status") == "编写中":
                    report["status"] = "已提交"
                    report["pending"] = False
