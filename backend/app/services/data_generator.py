"""数据生成器：创建种子数据的模拟记录，用于测试和演示。每个模块各生成一批带有真实感字段值的记录。"""
from __future__ import annotations

import random
import re
from datetime import datetime, timedelta


class DataGenerator:
    """批量生成各模块的测试数据，字段值包含真实感的海洋学数据。"""

    STATION_NAMES = ["黄海监测站A1", "东海监测站B2", "南海监测站C3", "渤海湾站D4", "北部湾站E5",
                     "胶州湾站F6", "长江口站G7", "舟山站H8", "台湾海峡站I9", "珠江口站J10"]
    SEA_AREAS = ["黄海北部", "东海中部", "南海北部", "渤海湾", "北部湾",
                 "胶州湾", "长江口", "舟山海域", "台湾海峡", "珠江口"]
    COORDS = ["121.5E,37.8N", "123.2E,29.5N", "114.8E,21.3N", "119.0E,38.5N", "108.5E,20.1N",
              "120.3E,36.1N", "122.1E,31.2N", "122.3E,30.0N", "120.5E,24.5N", "113.5E,22.2N"]
    TYPES = ["综合监测站", "浮标站", "深层监测站", "近岸监测站", "临时站",
             "河口站", "珊瑚礁站", "海草床站", "牡蛎礁站", "养殖区站"]
    PEOPLE = ["张海洋", "李海风", "王波涛", "赵岸线", "刘海藻", "陈浮游", "林生物",
              "杨底栖", "周沉积", "吴赤潮", "马模型", "薛数值", "秦精度", "孔报告",
              "江山河", "魏审核", "郑环保", "孙地貌", "黄设备", "钱测绘",
              "冯水质", "韩营养", "孟生物", "董赤潮", "何航次"]

    ALGAE_SPECIES = ["东海原甲藻", "米氏凯伦藻", "中肋骨条藻", "夜光藻", "锥状斯克里普藻",
                     "赤潮异湾藻", "链状亚历山大藻", "旋沟藻", "海洋原甲藻", "柔弱菱形藻",
                     "角毛藻", "具齿原甲藻", "海洋卡盾藻", "棕囊藻", "球形棕囊藻"]
    POLLUTION_TYPES = ["有机污染", "油污", "重金属", "营养盐", "热污染", "固体废弃物", "放射性",
                       "抗生素", "微塑料", "农药残留", "POPs持久性有机物", "多环芳烃"]
    EQUIPMENT_TYPES = ["水质多参数仪", "海流计ADCP", "营养盐自动分析仪", "气象站", "CTD剖面仪",
                       "浊度计", "pH传感器", "溶解氧探头", "叶绿素荧光计", "波浪浮标",
                       "潮位计", "水听器", "油污传感器", "底质摄像系统", "声学释放器"]

    @classmethod
    def _random_dt(cls) -> str:
        return (datetime(2024, 1, 1) + timedelta(days=random.randint(0, 700))).strftime("%Y-%m-%d")

    @classmethod
    def station_record(cls, idx: int) -> dict:
        i = (idx - 1) % len(cls.STATION_NAMES)
        statuses = ["待建站", "已建站", "运行中", "运行中", "已停用"]
        st = random.choice(statuses)
        return {
            "id": idx, "status": st, "pending": st != "运行中",
            "abnormal": st == "已停用",
            "站点编号": f"STAT-{idx:04d}", "站点名称": cls.STATION_NAMES[i],
            "所属海域": random.choice(cls.SEA_AREAS), "经纬坐标": cls.COORDS[i],
            "站点类型": random.choice(cls.TYPES), "建站日期": cls._random_dt(),
            "登记人": random.choice(cls.PEOPLE), "备注说明": f"生成记录#{idx}",
        }

    @classmethod
    def quality_record(cls, idx: int) -> dict:
        temp = round(random.uniform(10, 30), 1); sal = round(random.uniform(28, 35), 1)
        do_val = round(random.uniform(3, 9), 1); ph = round(random.uniform(7.5, 8.5), 2)
        turb = round(random.uniform(1, 20), 1)
        statuses = ["待采集", "已采集", "已上传", "异常数据"]
        st = random.choice(statuses)
        return {"id": idx, "status": st, "pending": st in ("待采集","已采集"),
                "abnormal": st == "异常数据", "监测站点": random.choice(cls.STATION_NAMES),
                "水温读数": f"{temp}℃", "盐度读数": f"{sal}psu",
                "溶解氧": f"{do_val}mg/L", "pH值": str(ph), "浊度": f"{turb}NTU",
                "监测时间": cls._random_dt(), "备注说明": f"生成#{idx}"}

    @classmethod
    def nutrient_record(cls, idx: int) -> dict:
        n = round(random.uniform(1, 35), 2); p = round(random.uniform(0.1, 2.5), 2)
        si = round(random.uniform(2, 18), 1); nh4 = round(random.uniform(0.3, 6), 2)
        statuses = ["待采集", "已采集", "已分析", "超标预警"]
        st = random.choice(statuses)
        return {"id": idx, "status": st, "pending": st in ("待采集","已采集"),
                "abnormal": st == "超标预警", "监测站点": random.choice(cls.STATION_NAMES),
                "硝酸盐浓度": f"{n}μmol/L", "磷酸盐浓度": f"{p}μmol/L",
                "硅酸盐浓度": f"{si}μmol/L", "氨氮浓度": f"{nh4}μmol/L",
                "采样深度": random.choice(["表层","中层","底层"]),
                "监测时间": cls._random_dt(), "备注说明": f"生成#{idx}"}

    @classmethod
    def plankton_record(cls, idx: int) -> dict:
        densities = ["85ind/m³","125ind/m³","340ind/m³","650ind/m³","1200ind/m³","4500cells/L","88ind/m³","210ind/m³"]
        species = ["中华哲水蚤","拟哲水蚤","磷虾类","夜光藻","圆筛藻","角毛藻","根管藻","翼足类","水母类"]
        statuses = ["待调查","已调查","已鉴定","已归档"]
        st = random.choice(statuses)
        density = random.choice(densities)
        count = re.sub(r"\D", "", density) or "0"
        return {"id": idx, "status": st, "pending": st in ("待调查","已调查"),
                "abnormal": random.choice([True,False,False]),
                "调查站点": random.choice(cls.STATION_NAMES),
                "网具型号": random.choice(["WP2-200μm","Bongo-300μm","Multinet-500μm"]),
                "采样深度": random.choice(["0-50m","0-100m","0-200m","0-500m"]),
                "网次": f"第{random.randint(1,2)}网",
                "优势物种": random.choice(species), "个体计数": count, "个体密度": density,
                "调查人": random.choice(cls.PEOPLE), "调查日期": cls._random_dt(),
                "网样核验": "待核验" if st == "待调查" else "检查通过",
                "备注说明": f"生成#{idx}"}

    @classmethod
    def benthos_record(cls, idx: int) -> dict:
        substrates = ["泥质粉砂","砂质泥","泥质","粗砂","砾石","软泥","珊瑚碎屑"]
        organisms = ["多毛类12种","软体动物8种","甲壳类15种","棘皮动物5种","混合群落","珊瑚礁群落"]
        statuses = ["待调查","已调查","已鉴定","已分析"]
        st = random.choice(statuses)
        return {"id": idx, "status": st, "pending": st in ("待调查","已调查"),
                "abnormal": random.choice([True,False,False]),
                "调查站点": random.choice(cls.STATION_NAMES),
                "底质类型": random.choice(substrates),
                "采样工具": random.choice(["箱式采样器0.1m²","抓斗式采泥器","柱状采样器"]),
                "物种组成": random.choice(organisms),
                "生物量": f"{round(random.uniform(5,80),1)}g/m²",
                "调查人": random.choice(cls.PEOPLE), "调查日期": cls._random_dt(),
                "备注说明": f"生成#{idx}"}

    @classmethod
    def sediment_record(cls, idx: int) -> dict:
        comps = ["粉砂65%粘土25%砂10%","砂55%粉砂30%粘土15%","粘土70%粉砂25%砂5%","粉砂50%砂40%粘土10%"]
        metals = [f"Cu {random.randint(5,50)}mg/kg, Pb {random.randint(5,30)}mg/kg, Zn {random.randint(10,100)}mg/kg" for _ in range(4)]
        statuses = ["待分析","分析中","已提交","已复核"]
        st = random.choice(statuses)
        return {"id": idx, "status": st, "pending": st in ("待分析","分析中"),
                "abnormal": random.choice([True,False,False]),
                "采样站点": random.choice(cls.STATION_NAMES),
                "采样深度": random.choice(["0-5cm","0-10cm","0-15cm","5-20cm"]),
                "粒度组成": random.choice(comps),
                "有机碳含量": f"{round(random.uniform(0.2,3.5),2)}%",
                "重金属指标": random.choice(metals),
                "分析人": random.choice(cls.PEOPLE), "分析日期": cls._random_dt(),
                "备注说明": f"生成#{idx}"}

    @classmethod
    def redtide_record(cls, idx: int) -> dict:
        statuses = ["已发现","已上报","持续中","已消散"]
        st = random.choice(statuses)
        return {"id": idx, "status": st, "pending": st in ("已发现","已上报"),
                "abnormal": st == "持续中",
                "发生海域": random.choice(cls.SEA_AREAS),
                "优势藻种": random.choice(cls.ALGAE_SPECIES),
                "藻密度": f"{random.randint(500,5000)}cells/mL",
                "影响面积": f"{random.randint(5,150)}km²",
                "持续天数": str(random.randint(1,30)),
                "记录人": random.choice(cls.PEOPLE), "发现日期": cls._random_dt(),
                "备注说明": f"生成#{idx}"}

    @classmethod
    def meteo_record(cls, idx: int) -> dict:
        statuses = ["待观测","已记录","已同步","恶劣海况"]
        st = random.choice(statuses)
        d = ["北","南","东","西","东南","东北","西南","西北"]
        return {"id": idx, "status": st, "pending": st in ("待观测","已记录"),
                "abnormal": st == "恶劣海况",
                "观测站点": random.choice(cls.STATION_NAMES),
                "风速读数": f"{round(random.uniform(1,30),1)}m/s",
                "风向数据": f"{random.choice(d)}{random.randint(0,359)}°",
                "气温读数": f"{round(random.uniform(-5,35),1)}℃",
                "气压读数": f"{round(random.uniform(980,1030),1)}hPa",
                "相对湿度": f"{random.randint(40,95)}%",
                "观测时间": cls._random_dt(), "备注说明": f"生成#{idx}"}

    @classmethod
    def current_record(cls, idx: int) -> dict:
        statuses = ["待测量","已测量","已校验","数据异常"]
        st = random.choice(statuses)
        d = ["北","南","东","西","西北","东北","西南","东南"]
        return {"id": idx, "status": st, "pending": st in ("待测量","已测量"),
                "abnormal": st == "数据异常",
                "测量站点": random.choice(cls.STATION_NAMES),
                "流速数据": f"{round(random.uniform(0.1,2.0),2)}m/s",
                "流向数据": f"{random.choice(d)}{random.randint(0,359)}°",
                "测量层次": random.choice(["表层","50m层","100m层","200m层","底层"]),
                "测量方法": random.choice(["ADCP声学多普勒","ADCP锚系观测","ADCP走航"]),
                "测量人": random.choice(cls.PEOPLE), "测量时间": cls._random_dt(),
                "备注说明": f"生成#{idx}"}

    @classmethod
    def biodiversity_record(cls, idx: int) -> dict:
        shannon = round(random.uniform(0.5,4.5),2); simpson = round(random.uniform(0.2,0.95),2)
        richness = random.randint(5,80); evenness = round(random.uniform(0.2,0.9),2)
        statuses = ["待评估","已评估","已复核","需重算"]
        st = random.choice(statuses)
        return {"id": idx, "status": st, "pending": st in ("待评估","已评估"),
                "abnormal": shannon < 1.5, "评估区域": random.choice(cls.STATION_NAMES),
                "Shannon指数": str(shannon), "Simpson指数": str(simpson),
                "物种丰富度": f"{richness}种", "均匀度指数": str(evenness),
                "评估人": random.choice(cls.PEOPLE), "评估日期": cls._random_dt(),
                "备注说明": f"生成#{idx}"}

    @classmethod
    def pollution_record(cls, idx: int) -> dict:
        statuses = ["待排查","排查中","已提交","已确认"]
        st = random.choice(statuses)
        return {"id": idx, "status": st, "pending": st in ("待排查","排查中"),
                "abnormal": st == "已确认", "排查区域": random.choice(cls.STATION_NAMES),
                "污染类型": random.choice(cls.POLLUTION_TYPES),
                "疑似来源": random.choice(["沿岸养殖场","港口航运","沿岸工业","河流输入","大气沉降","未知","海上平台","船舶压舱水"]),
                "污染程度": random.choice(["轻度","中度","重度","待评估"]),
                "排查人员": random.choice(cls.PEOPLE), "排查日期": cls._random_dt(),
                "排查状态": st, "备注说明": f"生成#{idx}"}

    @classmethod
    def habitat_record(cls, idx: int) -> dict:
        statuses = ["待绘制","已绘制","已发布","待更新"]
        st = random.choice(statuses)
        names = ["海底地貌图","栖息地分布图","赤潮敏感区图","底质类型图","植被分布图","珊瑚礁分布图"]
        substrates = ["泥质粉砂","砂质泥","泥质","粗砂","砾石","珊瑚礁","岩石","软泥"]
        veg = ["无大型海藻","稀疏海草床","红树林边缘","海藻床","无植被","珊瑚礁","海草甸","巨藻林"]
        terrains = ["缓坡陆架","大陆坡","浅湾","深海平原","珊瑚礁","海山","海沟","三角洲"]
        return {"id": idx, "status": st, "pending": st in ("待绘制","已绘制"),
                "abnormal": random.choice([True,False,False]),
                "图层名称": random.choice(names), "覆盖海域": random.choice(cls.STATION_NAMES),
                "底质类型": random.choice(substrates), "植被分布": random.choice(veg),
                "地形特征": random.choice(terrains),
                "制图人": random.choice(cls.PEOPLE), "更新日期": cls._random_dt(),
                "备注说明": f"生成#{idx}"}

    @classmethod
    def equipment_record(cls, idx: int) -> dict:
        statuses = ["待部署","已部署","运行中","已回收"]
        st = random.choice(statuses)
        return {"id": idx, "status": st, "pending": st in ("待部署","已部署"),
                "abnormal": random.choice([True,False,False]),
                "设备编号": f"EQUI-{idx:04d}",
                "设备类型": random.choice(cls.EQUIPMENT_TYPES),
                "部署站点": random.choice(cls.STATION_NAMES),
                "部署深度": f"{random.randint(5,2000)}m",
                "回收日期": (datetime(2026,1,1)+timedelta(days=random.randint(30,700))).strftime("%Y-%m-%d"),
                "负责人": random.choice(cls.PEOPLE), "设备状态": st,
                "备注说明": f"生成#{idx}"}

    @classmethod
    def calibration_record(cls, idx: int) -> dict:
        statuses = ["待校准","已校准","已确认","不合格"]
        st = random.choice(statuses)
        standard = round(random.uniform(5,50),2)
        deviation = round(random.uniform(-0.5,0.5),2) if random.random()>0.15 else round(random.uniform(-8,8),2)
        measured = round(standard+deviation,2)
        items = ["温度传感器","盐度传感器","硝酸盐传感器","ADCP流速精度","pH传感器","溶解氧探头","叶绿素荧光计"]
        return {"id": idx, "status": st, "pending": st in ("待校准","已校准"),
                "abnormal": abs(deviation)>2,
                "仪器编号": f"EQUI-{random.randint(1,20):04d}",
                "校准项目": random.choice(items), "标准值": str(standard),
                "实测值": str(measured),
                "偏差分析": f"{abs(deviation):.2f}偏差 {'在允许范围内' if abs(deviation)<=2 else '超过允许范围'}",
                "校准人": random.choice(cls.PEOPLE), "校准日期": cls._random_dt(),
                "备注说明": f"生成#{idx}"}

    @classmethod
    def voyage_record(cls, idx: int) -> dict:
        targets = ["生态系统综合调查","黑潮变异影响","冷水团生态","赤潮专项调查",
                   "海洋酸化监测","生物多样性普查","污染基线调查","海底地形测绘",
                   "渔业资源评估","珊瑚礁健康调查","海洋垃圾调查","声学探测"]
        ships = ["科学1号","向阳红18","实验3号","东方红2","探索1号","大洋1号","北斗"]
        statuses = ["策划中","已确认","执行中","已完成"]
        st = random.choice(statuses)
        return {"id": idx, "status": st, "pending": st in ("策划中","已确认"),
                "abnormal": random.choice([True,False,False]),
                "航次编号": f"RESE-{idx:04d}",
                "调查海域": random.choice(cls.SEA_AREAS),
                "起止日期": f"2026-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
                "调查目标": random.choice(targets),
                "参与人员": "、".join(random.sample(cls.PEOPLE,k=min(4,len(cls.PEOPLE)))),
                "船舶名称": random.choice(ships), "航次状态": st,
                "备注说明": f"生成#{idx}"}

    @classmethod
    def model_record(cls, idx: int) -> dict:
        models = ["ROMS区域海洋模式","FVCOM非结构化网格","MIKE3水动力模型","HYCOM全球模式","SWAN波浪模式"]
        themes = ["环流模拟","赤潮漂移预测","营养盐扩散","温盐结构","风暴潮","波浪模拟","生态系统","沉积物输运"]
        statuses = ["待模拟","模拟中","已提交","已验证"]
        st = random.choice(statuses)
        return {"id": idx, "status": st, "pending": st in ("待模拟","模拟中"),
                "abnormal": random.choice([True,False,False]),
                "模拟主题": f"{random.choice(cls.SEA_AREAS)}{random.choice(themes)}",
                "模型类型": random.choice(models),
                "输入参数": random.choice(["NCEP风场+TMD潮汐","海气耦合+生物","河流输入+大气","GFS+HYCOM边界","ECMWF+河流"]),
                "模拟结果": random.choice(["与实测一致","计算中","扩散范围85km²","模拟偏差<5%","波动误差<10%"]),
                "验证状态": random.choice(["通过验证","待验证","待验证"]),
                "操作人": random.choice(cls.PEOPLE), "模拟日期": cls._random_dt(),
                "备注说明": f"生成#{idx}"}

    @classmethod
    def assessment_record(cls, idx: int) -> dict:
        grades = ["良好","一般","较差","优秀"]
        grade = random.choice(grades)
        statuses = ["编写中","已提交","已审定","已发布"]
        st = random.choice(statuses)
        conclusions = ["水质达标，生物多样性维持在较高水平","营养盐浓度较去年上升15%",
                       "赤潮导致溶解氧下降","各项指标在安全范围内","重金属含量异常需进一步调查",
                       "微塑料检出率升高需关注","珊瑚礁白化现象明显","海草床面积减少30%"]
        return {"id": idx, "status": st, "pending": st in ("编写中","已提交"),
                "abnormal": grade=="较差",
                "报告标题": f"{random.randint(2024,2026)}年{random.choice(cls.SEA_AREAS)}环境质量评价报告",
                "监测周期": f"2026年{random.randint(1,12)}-{random.randint(1,12)}月",
                "评价海域": random.choice(cls.STATION_NAMES),
                "环境等级": grade, "主要结论": random.choice(conclusions),
                "编制人": random.choice(cls.PEOPLE), "报告状态": st,
                "备注说明": f"生成#{idx}"}

    @classmethod
    def cooperation_record(cls, idx: int) -> dict:
        units = ["中国海洋大学","中科院海洋研究所","国家海洋环境监测中心","华东师范大学",
                 "厦门大学","中山大学","上海海洋大学","自然资源部第一海洋研究所",
                 "北京大学","同济大学","浙江大学","河海大学","大连海洋大学"]
        contents = ["生态系统调查","赤潮监测合作","污染源排查","沉积物分析","模型联合开发",
                    "生物多样性评估","遥感监测","浮游生物鉴定","底栖生态研究",
                    "水产养殖环境评估","海洋保护区规划","生态修复技术研发"]
        statuses = ["待确认","已确认","协作中","已结束"]
        st = random.choice(statuses)
        surnames = "赵钱孙李周吴郑王冯陈褚卫蒋沈韩杨朱秦尤许何吕施张"
        titles = ["教授","研究员","高工","主任","所长","博士","站长"]
        return {"id": idx, "status": st, "pending": st in ("待确认","已确认"),
                "abnormal": random.choice([True,False,False]),
                "单位名称": random.choice(units),
                "协作内容": random.choice(contents),
                "协作周期": f"202{random.randint(5,9)}-202{random.randint(6,9)}",
                "联系人": f"{random.choice(surnames)}{random.choice(titles)}",
                "联系方式": f"138{random.randint(10000000,99999999)}",
                "登记人": random.choice(cls.PEOPLE), "协作状态": st,
                "备注说明": f"生成#{idx}"}

    MODULE_GENERATORS = {
        "station_register": station_record,
        "water_quality": quality_record,
        "plankton_survey": plankton_record,
        "benthos_survey": benthos_record,
        "sediment_analysis": sediment_record,
        "nutrient_monitor": nutrient_record,
        "red_tide_alert": redtide_record,
        "meteorological_obs": meteo_record,
        "current_measure": current_record,
        "biodiversity_index": biodiversity_record,
        "pollution_source": pollution_record,
        "habitat_map": habitat_record,
        "equipment_deploy": equipment_record,
        "data_calibration": calibration_record,
        "research_voyage": voyage_record,
        "model_simulation": model_record,
        "assessment_report": assessment_record,
        "cooperation_unit": cooperation_record,
    }

    @classmethod
    def generate(cls, count: int = 5) -> dict[str, list[dict]]:
        data: dict[str, list[dict]] = {}
        start_id = 10
        for module, generator in cls.MODULE_GENERATORS.items():
            records = [generator.__func__(cls, start_id + i) for i in range(count)]
            data[module] = records
            start_id += count
        return data

    @classmethod
    def generate_single(cls, module: str, count: int) -> list[dict]:
        generator = cls.MODULE_GENERATORS.get(module)
        if not generator:
            return []
        return [generator.__func__(cls, i + 100) for i in range(count)]


generator = DataGenerator()