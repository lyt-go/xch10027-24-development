"""评价报告领域服务：整合多样性评估和污染数据，生成环境质量评价报告。

航次报告认可明示网次和深度的限定复核：
- 报告依据按浮游调查有效材料单实时核对，先覆盖仍有效的网次；
- 当前组仍未完成时，报告能追到需复采的地点和人。
"""
from __future__ import annotations

from app.services.base import BaseModuleService
from app.services.cross_module import CrossModule
from app.services.plankton_survey import (
    material_summary,
    tow_label,
    valid_material_list,
)
from app.store import store


class AssessmentReportService(BaseModuleService):
    MODULE = "assessment_report"
    ENTITY = "报告档案"
    OPERATION_TERM = "提交报告"
    ACTION_HOLD = None
    LIST_FIELDS = ["报告标题", "监测周期", "评价海域", "环境等级", "主要结论", "编制人", "报告状态", "备注说明"]
    REQUIRED_FIELDS = ["报告标题", "监测周期", "评价海域"]
    STATUS_ORDER = ["编写中", "已提交", "已审定", "已发布"]
    ACTION_RULES = {"提交报告": "已提交", "审定通过": "已审定", "发布报告": "已发布"}
    NEGATIVE_ACTIONS = []

    def list_entries(self, *, filters=None, keyword=None, status=None, page=1, size=20):
        items, total = super().list_entries(filters=filters, keyword=keyword, status=status, page=page, size=size)
        for item in items:
            area = item.get("评价海域", "")
            biodiversity = CrossModule.biodiversity_for_area(store, area)
            pollution = CrossModule.pollution_for_area(store, area)
            chain = CrossModule.chain_bio_to_assessment(store, area)
            item["_link_biodiversity"] = len(biodiversity)
            item["_link_pollution"] = len(pollution)
            item["_bio_health"] = chain.get("health", "未知")
            item["_avg_shannon"] = chain.get("avg_shannon", 0)
            self._enrich_material_basis(item, biodiversity)
        return items, total

    def get_entry(self, entry_id: int):
        entry = super().get_entry(entry_id)
        if entry is None:
            return None
        detail = dict(entry)
        area = detail.get("评价海域", "")
        biodiversity = CrossModule.biodiversity_for_area(store, area)
        self._enrich_material_basis(detail, biodiversity)
        return detail

    @staticmethod
    def _enrich_material_basis(item: dict, biodiversity: list[dict]) -> None:
        """按浮游调查有效材料单核对报告依据，并追需复采的地点和人。"""
        area = item.get("评价海域", "")
        # 认可明示网次和深度的限定复核：已复核评估留存的实际采用网次。
        reviews = [r for r in biodiversity
                   if r.get("status") == "已复核" and r.get("采用网次")]
        item["限定复核"] = [
            {
                "评估记录": r.get("id"),
                "评估人": r.get("评估人", ""),
                "采用网次": list(r.get("采用网次") or []),
                "材料单时间": r.get("材料单时间", ""),
            }
            for r in reviews
        ]
        actual_tows: list[str] = []
        for r in reviews:
            for label in r.get("采用网次") or []:
                if label not in actual_tows:
                    actual_tows.append(label)
        item["实际采用网次"] = actual_tows
        # 报告依据：当前仍有效的网样（破网缺样不能算零），按网次顺序先覆盖。
        valid = valid_material_list(area)
        item["报告依据"] = [tow_label(r) for r in valid]
        summary = material_summary(area)
        needs = summary["需复采"]
        item["需复采"] = needs
        item["剩余复采数量"] = summary["剩余复采数量"]
        item["整组状态"] = summary["整组状态"]
        covered = "、".join(str(r.get("网次") or "未编网次") for r in valid) or "无"
        pending = "、".join(
            f"{n['网次']}({n['地点']}·{n['复采人']})" for n in needs
        ) or "无"
        item["依据覆盖"] = f"已覆盖：{covered}；待复采：{pending}"
        item["_link_valid_material"] = len(valid)
        item["_link_resample"] = len(needs)

    def _on_status_change(self, entry_id: int, action: str, target: str) -> None:
        if target == "已审定":
            entry = store.find(self.MODULE, entry_id)
            if entry:
                area = entry.get("评价海域", "")
                for r in store.rows("station_register"):
                    if area in r.get("所属海域", "") and r.get("status") == "运行中":
                        r["备注说明"] = f"已关联报告{entry_id}"
