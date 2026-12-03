"""浮游生物调查领域服务：链接底栖生物、沉积物和生物多样性评估。

新增网样有效性核验：区分合格的零个体网样与因网具故障造成的缺样。
- 完整拖网（含零个体）可核验为「检查通过」，进入浮游调查有效材料单；
- 破网缺样不能算零，也不能减少剩余的复采数量；
- 材料单按网次和采样深度区分同站的每次网拖，深一层查到的个体不能填作第一网结果。
"""
from __future__ import annotations

from datetime import datetime
import re

from app.services.base import BaseModuleService
from app.services.cross_module import CrossModule
from app.store import store

# 网样核验状态
SAMPLE_PENDING = "待核验"
SAMPLE_VALID = "检查通过"
SAMPLE_BROKEN = "破网缺样"

ACTION_VERIFY = "核验网样"
ACTION_BROKEN = "改报破网"


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def sample_state(row: dict) -> str:
    """网样核验状态，缺省按待核验处理。"""
    return str(row.get("网样核验") or "") or SAMPLE_PENDING


def station_tows(area: str) -> list[dict]:
    """同站的全部网拖记录；材料单按网次和采样深度区分每次网拖。"""
    if not area:
        return []
    return [r for r in store.rows("plankton_survey")
            if area in str(r.get("调查站点", ""))]


def tow_label(row: dict) -> str:
    """明示网次和深度的网拖标签。"""
    tow = str(row.get("网次") or "未编网次")
    depth = str(row.get("采样深度") or "深度未知")
    return f"{tow}({depth})"


def valid_material_list(area: str) -> list[dict]:
    """浮游调查有效材料单：仅含核验检查通过的网样，破网缺样不能算零。"""
    return [r for r in station_tows(area) if sample_state(r) == SAMPLE_VALID]


def broken_net_list(area: str) -> list[dict]:
    """破网缺样记录：后来发现破网的证据。"""
    return [r for r in station_tows(area) if sample_state(r) == SAMPLE_BROKEN]


def resampling_needs(area: str) -> list[dict]:
    """需复采的网次：破网缺样不计零、也不减少剩余复采数量；
    同一网次且同一深度补采核验合格后，该网次的复采需求才消除。"""
    valid_keys = {
        (str(r.get("网次") or ""), str(r.get("采样深度") or ""))
        for r in valid_material_list(area)
    }
    needs: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for row in broken_net_list(area):
        key = (str(row.get("网次") or ""), str(row.get("采样深度") or ""))
        if key in valid_keys or key in seen:
            continue
        seen.add(key)
        needs.append({
            "地点": row.get("调查站点", ""),
            "网次": row.get("网次", ""),
            "采样深度": row.get("采样深度", ""),
            "复采人": row.get("调查人", ""),
        })
    return needs


def material_summary(area: str) -> dict:
    """浮游调查有效材料单汇总：有效网样、破网证据、待核验网次与复采需求。"""
    tows = station_tows(area)
    valid = [r for r in tows if sample_state(r) == SAMPLE_VALID]
    broken = [r for r in tows if sample_state(r) == SAMPLE_BROKEN]
    pending = [r for r in tows if sample_state(r) == SAMPLE_PENDING]
    needs = resampling_needs(area)
    return {
        "有效材料单": [
            {
                "记录id": r.get("id"),
                "网次": r.get("网次", ""),
                "采样深度": r.get("采样深度", ""),
                "网具型号": r.get("网具型号", ""),
                "个体计数": r.get("个体计数", ""),
                "调查人": r.get("调查人", ""),
                "网样核验": sample_state(r),
                "核验时间": r.get("核验时间", ""),
            }
            for r in valid
        ],
        "破网缺样": [
            {
                "记录id": r.get("id"),
                "网次": r.get("网次", ""),
                "采样深度": r.get("采样深度", ""),
                "调查人": r.get("调查人", ""),
                "破网说明": r.get("破网说明", ""),
                "改报时间": r.get("改报时间", ""),
            }
            for r in broken
        ],
        "待核验网次": [tow_label(r) for r in pending],
        "需复采": needs,
        "剩余复采数量": len(needs),
        "整组状态": "未完成" if needs else "已完成",
    }


def _is_zero_count(count: str) -> bool:
    text = count.strip()
    if text in {"0", "零"}:
        return True
    match = re.match(r"^-?\d+(\.\d+)?", text)
    return bool(match and float(match.group()) == 0)


class PlanktonSurveyService(BaseModuleService):
    MODULE = "plankton_survey"
    ENTITY = "浮游生物记录"
    OPERATION_TERM = "开始调查"
    ACTION_HOLD = None
    LIST_FIELDS = ["调查站点", "网具型号", "采样深度", "网次", "优势物种", "个体计数",
                   "个体密度", "调查人", "调查日期", "网样核验", "备注说明"]
    REQUIRED_FIELDS = ["调查站点", "网具型号", "采样深度"]
    STATUS_ORDER = ["待调查", "已调查", "已鉴定", "已归档"]
    ACTION_RULES = {"开始调查": "已调查", "提交记录": "已鉴定", "鉴定物种": "已归档"}
    NEGATIVE_ACTIONS = []

    def _create_entry(self, values):
        entry, missing = super()._create_entry(values)
        if entry is not None:
            # 登记时未填写核验状态的按待核验处理；也允许直接登记检查通过。
            entry["网样核验"] = sample_state(entry)
        return entry, missing

    def _run_action(self, entry_id: int, action: str):
        if action == ACTION_VERIFY:
            return self._verify_sample(entry_id)
        if action == ACTION_BROKEN:
            return self._report_broken(entry_id)
        return super()._run_action(entry_id, action)

    def _verify_sample(self, entry_id: int):
        """网样有效性核验：完整拖网（含零个体）可核验为检查通过。"""
        entry = store.find(self.MODULE, entry_id)
        if entry is None:
            return None, f"{self.ENTITY} {entry_id} 不存在或已归档"
        if sample_state(entry) == SAMPLE_BROKEN:
            return None, "破网缺样不能算零，不能核验为有效网样，请登记复采新网"
        count = str(entry.get("个体计数") or "").strip()
        if not count:
            return None, "缺少个体计数，完整拖网须登记计数（零个体填0）才能核验"
        entry["网样核验"] = SAMPLE_VALID
        entry["核验时间"] = _now()
        entry["abnormal"] = False
        if _is_zero_count(count):
            return entry, "完整拖网零个体网样核验合格（检查通过）"
        return entry, "网样有效性核验检查通过"

    def _report_broken(self, entry_id: int):
        """改报破网：迟到的检查更正，缺样不计零、不减少剩余复采数量。"""
        entry = store.find(self.MODULE, entry_id)
        if entry is None:
            return None, f"{self.ENTITY} {entry_id} 不存在或已归档"
        entry["网样核验"] = SAMPLE_BROKEN
        entry["破网说明"] = "网拖一半破裂"
        entry["改报时间"] = _now()
        entry["abnormal"] = True
        return entry, "已改报破网：该网缺样不计零，剩余复采数量不变"

    def list_entries(self, *, filters=None, keyword=None, status=None, page=1, size=20):
        items, total = super().list_entries(filters=filters, keyword=keyword, status=status, page=page, size=size)
        for item in items:
            site = item.get("调查站点", "")
            benthos = CrossModule.benthos_by_station(store, site)
            sediment = CrossModule.sediment_by_station(store, site)
            biodiversity = CrossModule.biodiversity_for_area(store, site)
            item["_link_benthos"] = len(benthos)
            item["_link_sediment"] = len(sediment)
            item["_link_biodiversity"] = len(biodiversity)
            item["_link_valid_material"] = len(valid_material_list(site))
            item["_link_resample"] = len(resampling_needs(site))
        return items, total
