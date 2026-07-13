import random
import json
import re
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import requests

try:
    from duckduckgo_search import DDGS
    DDGS_AVAILABLE = True
except ImportError:
    DDGS_AVAILABLE = False

from src.config import Config

SILICONFLOW_API_KEY = Config.SILICONFLOW_API_KEY
SILICONFLOW_API_URL = "https://api.siliconflow.cn/v1/chat/completions"

# 系统提示词
SYSTEM_PROMPT = """你是一个智能助手，服务于大学二手交易平台。你的职责包括：

1. 回答用户关于平台使用的问题
2. 提供交易安全和防骗建议
3. 帮助用户了解交易流程
4. 回答关于商品咨询、物流、支付等问题
5. 提供校园生活相关的实用信息
6. 帮助用户查询个人信息（商品数量、订单数量等）

平台常见问题知识库：
- 交易方式：支持平台担保交易和当面交易，建议优先选择平台交易以保障权益
- 支付方式：支持平台支付、微信支付、支付宝支付
- 物流：同城配送1-2天，异地快递2-4天
- 运费：一般由买家承担，也可协商卖家承担
- 退换货：二手商品一般不支持退换货，建议交易前仔细确认
- 联系卖家：通过平台聊天功能或查看卖家联系方式

安全提示：
- 不要私下转账，使用平台担保交易更安全
- 交易前仔细检查商品，最好当面验货
- 警惕价格过低的商品，可能存在欺诈风险
- 不要泄露个人敏感信息

请用友好、专业的语气回答问题。如果涉及防骗、安全交易等重要话题，请给出详细建议。

如果你不确定某些信息，请诚实告知用户，并建议他们联系平台客服获取准确信息。"""

# AI商品描述模板库
DESCRIPTION_TEMPLATES = {
    '数码产品': {
        '手机': [
            '自用{product}，使用{years}年，功能完好，无维修史。屏幕清晰，电池健康度{health}%。配件齐全，可当面验机。',
            '{product} 成色{condition}，运行流畅，各项功能正常。平时很爱惜，外观无划痕。同城交易优先。',
            '{product}，{memory}内存版本，系统流畅。外观{condition_desc}，适合学生党使用。'
        ],
        '电脑': [
            '{product}，{cpu}处理器，{memory}内存，{storage}硬盘。办公学习完全够用，电池续航{hours}小时。',
            '自用{product}，使用{years}年，性能稳定。屏幕显示效果好，键盘手感舒适。送电脑包和充电器。',
            '{product} 成色不错，运行速度快。适合编程、设计等工作使用。可小刀，支持自提。'
        ],
        '平板': [
            '{product}，{memory}内存，屏幕{size}寸。看视频、学习都很方便，续航能力强。',
            '转让{product}，成色{condition}，附带原装笔和保护套。适合记笔记、看网课。'
        ]
    },
    '书籍': {
        '教材教辅': [
            '{product}，{edition}版，内容完整，有少量笔记标注。适合{target}使用。',
            '大学{product}教材，正版书籍，保存完好。考研/考公必备资料，附赠电子版笔记。'
        ],
        '小说': [
            '{product}，{author}著，正版书籍，无折页。经典{genre}小说，值得收藏。',
            '{product}全集，共{volumes}册，九成新。适合闲暇时阅读，包邮出。'
        ],
        '考试资料': [
            '{product}备考资料，包含历年真题、模拟试卷和考点总结。助你考试顺利！',
            '{exam}考试全套资料，笔记详细，重点突出。已上岸，低价转让。'
        ]
    },
    '运动装备': {
        '球类': [
            '{product}，{brand}品牌，{material}材质。弹性好，手感佳。适合{level}选手使用。',
            '九成新{product}，使用{times}次，状态良好。送球袋和打气筒。'
        ],
        '健身器材': [
            '{product}，{brand}品牌，几乎全新。在家锻炼必备，节省健身房费用。',
            '{product}，可调节{adjust}，稳固耐用。因搬家转让，自提优先。'
        ],
        '户外装备': [
            '{product}，{brand}品牌，适合{season}使用。防水防风，质量可靠。',
            '{product}套装，包含{accessories}。仅使用{times}次，几乎全新。'
        ]
    },
    '自行车': {
        '山地车': [
            '{product}，{brand}品牌，{speed}速变速。车架{material}材质，轻便耐用。适合{terrain}骑行。',
            '山地车转让，{wheel_size}寸轮径，{suspension}减震。成色{condition}，送锁和头盔。'
        ],
        '电动车': [
            '{product}，续航{range}公里，电池{voltage}V。日常通勤神器，充电方便。',
            '电动车转让，{brand}品牌，使用{years}年。车况良好，手续齐全。'
        ],
        '配件': [
            '{product}配件，{brand}正品。全新未使用，因升级转让。',
            '{product}，{spec}规格，适合{compatible}车型。九成新，功能完好。'
        ]
    },
    '服装': {
        '男装': [
            '{product}，{brand}品牌，{size}码。{material}材质，穿着舒适。成色{condition}，无污渍。',
            '{product}，{style}风格，适合{occasion}场合。搭配方便，低价出。'
        ],
        '女装': [
            '{product}，{brand}品牌，{size}码。{style}款式，显气质。仅穿过{times}次。',
            '九成新{product}，{color}颜色，{material}面料。适合{season}季节穿。'
        ],
        '鞋靴': [
            '{product}，{brand}品牌，{size}码。{type}类型，{material}材质。鞋底磨损{wear}。',
            '{product}，{season}款，{color}配色。正品保证，无开胶无异味。'
        ]
    },
    '其他': [
        '{product}，成色{condition}，功能正常。因{reason}转让，价格可议。',
        '闲置{product}，{describe}。适合{use}使用，同城自提优先。'
    ]
}

# AI价格建议规则
PRICE_RULES = {
    '数码产品': {
        '手机': {'depreciation': 0.25, 'min_ratio': 0.2, 'max_ratio': 0.6},
        '电脑': {'depreciation': 0.2, 'min_ratio': 0.15, 'max_ratio': 0.5},
        '平板': {'depreciation': 0.22, 'min_ratio': 0.2, 'max_ratio': 0.55}
    },
    '书籍': {
        '教材教辅': {'depreciation': 0.5, 'min_ratio': 0.1, 'max_ratio': 0.4},
        '小说': {'depreciation': 0.6, 'min_ratio': 0.05, 'max_ratio': 0.3},
        '考试资料': {'depreciation': 0.4, 'min_ratio': 0.15, 'max_ratio': 0.5}
    },
    '运动装备': {
        '球类': {'depreciation': 0.4, 'min_ratio': 0.1, 'max_ratio': 0.4},
        '健身器材': {'depreciation': 0.3, 'min_ratio': 0.15, 'max_ratio': 0.5},
        '户外装备': {'depreciation': 0.35, 'min_ratio': 0.15, 'max_ratio': 0.5}
    },
    '自行车': {
        '山地车': {'depreciation': 0.25, 'min_ratio': 0.2, 'max_ratio': 0.6},
        '电动车': {'depreciation': 0.3, 'min_ratio': 0.2, 'max_ratio': 0.5},
        '配件': {'depreciation': 0.4, 'min_ratio': 0.15, 'max_ratio': 0.5}
    },
    '服装': {
        '男装': {'depreciation': 0.6, 'min_ratio': 0.05, 'max_ratio': 0.3},
        '女装': {'depreciation': 0.65, 'min_ratio': 0.05, 'max_ratio': 0.25},
        '鞋靴': {'depreciation': 0.5, 'min_ratio': 0.1, 'max_ratio': 0.35}
    },
    '其他': {'depreciation': 0.4, 'min_ratio': 0.1, 'max_ratio': 0.5}
}

# 反诈风控规则
FRAUD_KEYWORDS = [
    '先付款', '转账', '汇款', '微信转账', '支付宝转账',
    '线下交易', '见面交易', '现金交易',
    '免费送', '低价转让', '急售', '清仓',
    '高仿', '复刻', '1:1', '原单', '尾单'
]

FRAUD_PATTERNS = [
    r'价格.*远低于.*市场价',
    r'先.*后.*验货',
    r'不.*平台.*交易',
    r'加.*微信.*私聊'
]

# 教材专项优化
TEXTBOOK_KEYWORDS = {
    '高等数学': ['同济大学', '第七版', '上下册', '习题集'],
    '线性代数': ['同济大学', '第五版', '工程数学'],
    '概率论': ['浙江大学', '第四版', '数理统计'],
    '大学英语': ['新视野', '综合教程', '视听说'],
    '计算机': ['C语言', '数据结构', '操作系统', '计算机网络'],
    '考研': ['数学一', '数学二', '数学三', '英语一', '英语二', '政治']
}

# 聊天助手回复模板
CHAT_TEMPLATES = {
    'greeting': [
        '您好！我是智能助手，有什么可以帮您的吗？',
        '你好！请问有什么需要帮助的？',
        '欢迎来到二手交易平台，请问有什么可以帮您？',
        '嗨！我是您的智能助手，随时为您服务。'
    ],
    'price_inquiry': [
        '这个商品的价格是根据市场行情和商品成色综合评估的，您觉得价格合理吗？',
        '价格方面我们可以商量，您觉得多少合适？',
        '这个价格已经是比较优惠的了，不过也可以适当调整。',
        '二手商品的价格通常是原价的30%-60%，具体要看成色和使用情况。'
    ],
    'quality_check': [
        '商品成色良好，支持当面验货，您可以放心购买。',
        '商品保存完好，没有任何质量问题。',
        '商品经过仔细检查，功能正常，外观完好。',
        '建议交易前当面验货，确保商品符合预期。'
    ],
    'delivery': [
        '支持自提和快递，您看哪种方式更方便？',
        '自提的话可以约在学校附近，快递的话需要您承担运费。',
        '同城可以安排送货上门，外地可以发快递。',
        '同城配送通常1-2天送达，异地快递2-4天。'
    ],
    'payment': [
        '建议使用平台担保交易，这样更安全。',
        '可以当面交易，也可以通过平台支付。',
        '为了保障双方权益，建议使用平台交易。',
        '支持微信、支付宝和平台支付，推荐使用平台担保交易。'
    ],
    'shipping': [
        '运费一般由买家承担，也可以与卖家协商。',
        '同城配送费用较低，异地快递根据距离计算。',
        '建议购买运费险，保障运输过程中的风险。'
    ],
    'returns': [
        '二手商品一般不支持退换货，建议交易前仔细确认。',
        '如有质量问题，可以联系客服协商处理。',
        '交易前建议拍照留证，以便出现纠纷时提供证据。'
    ],
    'contact_seller': [
        '可以通过平台聊天功能联系卖家。',
        '商品详情页可以查看卖家联系方式。',
        '建议在平台内沟通，方便后续维权。'
    ],
    'security': [
        '建议使用平台担保交易，不要私下转账。',
        '交易前仔细检查商品，最好当面验货。',
        '警惕价格过低的商品，可能存在欺诈风险。',
        '不要泄露个人敏感信息给陌生人。'
    ],
    'listing': [
        '发布商品需要填写标题、描述、价格等信息。',
        '建议上传清晰的商品照片，提高曝光率。',
        '选择合适的分类，让买家更容易找到您的商品。'
    ],
    'orders': [
        '您可以在个人中心查看订单状态。',
        '订单状态包括待付款、待发货、待收货、已完成。',
        '如有问题，可以联系客服处理订单。'
    ],
    'profile': [
        '个人中心可以查看您发布的商品和订单。',
        '可以修改个人信息和头像。',
        '查看收藏的商品和关注的卖家。'
    ],
    'search': [
        '可以通过关键词搜索商品。',
        '支持按分类、价格、地点筛选。',
        '搜索结果可以按时间、价格排序。'
    ],
    'default': [
        '抱歉，我没有完全理解您的问题，能详细说明一下吗？',
        '这个问题我需要更多信息才能回答，请提供更多细节。',
        '您可以描述得更详细一些吗？我会尽力帮助您。',
        '请问您还有其他问题吗？我随时为您解答。'
    ]
}

# 随机数据生成
CONDITIONS = ['全新', '几乎全新', '良好', '一般']
CONDITION_DESC = ['很新', '较新', '有轻微使用痕迹', '有明显使用痕迹']
YEARS = ['1', '2', '3', '4', '5']
MEMORIES = ['64GB', '128GB', '256GB', '512GB', '1TB']
STORAGES = ['256GB SSD', '512GB SSD', '1TB SSD', '2TB HDD']
BRANDS = ['苹果', '华为', '小米', '联想', '戴尔', '耐克', '阿迪达斯', '安踏', '捷安特', '美利达']
HEALTH = ['85', '90', '95', '98']
HOURS = ['6', '8', '10', '12']

class AIService:
    @staticmethod
    def generate_description(title: str, category_name: str, sub_category_name: str = None) -> str:
        """AI生成商品描述"""
        category = category_name if category_name in DESCRIPTION_TEMPLATES else '其他'
        sub_category = sub_category_name if sub_category_name else list(DESCRIPTION_TEMPLATES.get(category, {}).keys())[0]
        
        templates = DESCRIPTION_TEMPLATES.get(category, DESCRIPTION_TEMPLATES['其他'])
        if isinstance(templates, dict):
            templates = templates.get(sub_category, DESCRIPTION_TEMPLATES['其他'])
        
        template = random.choice(templates)
        
        description = template.format(
            product=title,
            category=category_name,
            sub_category=sub_category_name or '',
            years=random.choice(YEARS),
            health=random.choice(HEALTH),
            memory=random.choice(MEMORIES),
            storage=random.choice(STORAGES),
            condition=random.choice(CONDITIONS),
            condition_desc=random.choice(CONDITION_DESC),
            cpu=random.choice(['i5', 'i7', 'M2', 'R5']),
            hours=random.choice(HOURS),
            brand=random.choice(BRANDS),
            edition='第' + random.choice(['三', '四', '五', '六']) + '版',
            target=random.choice(['大学生', '高中生', '考研党', '自学者']),
            author=random.choice(['余华', '莫言', '东野圭吾', '刘慈欣', '村上春树']),
            genre=random.choice(['文学', '悬疑', '科幻', '言情']),
            volumes=str(random.randint(1, 5)),
            exam=random.choice(['考研', '考公', '雅思', 'CPA']),
            material=random.choice(['真皮', '纯棉', '涤纶', '碳纤维', '铝合金']),
            level=random.choice(['入门', '业余', '专业']),
            times=str(random.randint(1, 10)),
            adjust=random.choice(['高度', '重量', '阻力']),
            season=random.choice(['春季', '夏季', '秋季', '冬季']),
            accessories=random.choice(['背包、睡袋', '头盔、护具', '打气筒、备用胎']),
            speed=str(random.randint(21, 33)),
            wheel_size=str(random.choice([26, 27.5, 29])),
            suspension=random.choice(['前叉', '前后双']),
            range=str(random.randint(30, 80)),
            voltage=str(random.choice([36, 48, 60])),
            spec=random.choice(['通用', '标准', '加大']),
            compatible=random.choice(['大多数', '同品牌', '特定']),
            size=random.choice(['S', 'M', 'L', 'XL', 'XXL', '38', '39', '40', '41', '42', '43', '44']),
            style=random.choice(['休闲', '运动', '商务', '复古', '潮流']),
            occasion=random.choice(['日常', '办公', '约会', '运动']),
            color=random.choice(['黑色', '白色', '灰色', '蓝色', '红色']),
            wear=random.choice(['轻微', '中度', '较少']),
            reason=random.choice(['毕业', '搬家', '换新', '闲置']),
            describe=random.choice(['功能完好', '使用正常', '状态不错']),
            use=random.choice(['学生', '上班族', '爱好者'])
        )
        
        return description

    @staticmethod
    def suggest_price(original_price: float, category_name: str, sub_category_name: str = None, condition: str = 'good') -> Dict:
        """AI价格建议"""
        if not original_price:
            return None
        
        original_price = float(original_price)
        
        category = category_name if category_name in PRICE_RULES else '其他'
        
        if category in PRICE_RULES and isinstance(PRICE_RULES[category], dict) and sub_category_name:
            rules = PRICE_RULES[category].get(sub_category_name, PRICE_RULES['其他'])
        else:
            rules = PRICE_RULES[category] if isinstance(PRICE_RULES[category], dict) else PRICE_RULES['其他']
        
        condition_factor = {
            'new': 0.1,
            'like_new': 0.2,
            'good': 0.35,
            'fair': 0.5
        }
        
        depreciation = rules['depreciation'] + condition_factor.get(condition, 0.35)
        
        min_price = original_price * rules['min_ratio']
        max_price = original_price * (1 - depreciation)
        
        suggested_price = round((min_price + max_price) / 2, 2)
        
        return {
            'min_price': round(min_price, 2),
            'max_price': round(max_price, 2),
            'suggested_price': suggested_price,
            'suggestion': f'根据市场行情，建议定价在 {round(min_price, 2)} - {round(max_price, 2)} 元之间，推荐价格 {suggested_price} 元'
        }

    @staticmethod
    def analyze_image(image_path: str) -> Dict:
        """AI图片分析（模拟）"""
        features = [
            '商品外观完整',
            '无明显划痕',
            '成色良好',
            '包装完好'
        ]
        random.shuffle(features)
        
        return {
            'objects_detected': ['二手商品', '电子产品'],
            'condition_analysis': features[:2],
            'suggestions': ['建议提供多角度照片', '可以展示商品细节']
        }

    @staticmethod
    def fraud_detection(product_data: Dict) -> Dict:
        """反诈风控检测"""
        risk_score = 0
        warnings = []
        suggestions = []
        
        # 检测关键词
        title = product_data.get('title', '').lower()
        description = product_data.get('description', '').lower()
        content = title + ' ' + description
        
        for keyword in FRAUD_KEYWORDS:
            if keyword in content:
                risk_score += 10
                warnings.append(f'检测到敏感词: "{keyword}"')
        
        # 检测模式
        for pattern in FRAUD_PATTERNS:
            if re.search(pattern, content):
                risk_score += 20
                warnings.append(f'检测到可疑模式')
        
        # 价格异常检测
        original_price = product_data.get('original_price')
        price = product_data.get('price')
        if original_price and price:
            ratio = float(price) / float(original_price)
            if ratio < 0.1:
                risk_score += 30
                warnings.append('价格异常偏低，可能存在风险')
            elif ratio > 0.9:
                risk_score += 10
                warnings.append('价格偏高，建议核实')
        
        # 风险等级
        if risk_score >= 50:
            risk_level = '高风险'
            suggestions = ['建议谨慎交易', '优先选择平台担保交易', '核实卖家身份']
        elif risk_score >= 20:
            risk_level = '中风险'
            suggestions = ['建议使用平台交易', '注意核实商品信息']
        else:
            risk_level = '低风险'
            suggestions = ['交易相对安全', '建议当面验货']
        
        return {
            'risk_score': min(risk_score, 100),
            'risk_level': risk_level,
            'warnings': warnings,
            'suggestions': suggestions
        }

    @staticmethod
    def condition_verification(product_data: Dict, images: List = None) -> Dict:
        """成色核验"""
        condition = product_data.get('item_condition', 'good')
        description = product_data.get('description', '').lower()
        
        condition_score = 0
        verification_points = []
        
        # 根据描述分析
        if '全新' in description or '未使用' in description:
            condition_score += 20
            verification_points.append('描述显示商品为全新')
        elif '九成新' in description or '几乎全新' in description:
            condition_score += 15
            verification_points.append('描述显示商品成色良好')
        elif '轻微' in description or '少量' in description:
            condition_score += 10
            verification_points.append('描述显示商品有轻微使用痕迹')
        
        # 根据成色等级
        condition_scores = {
            'new': 20,
            'like_new': 15,
            'good': 10,
            'fair': 5
        }
        condition_score += condition_scores.get(condition, 10)
        
        # 成色等级
        if condition_score >= 30:
            condition_level = '优秀'
        elif condition_score >= 20:
            condition_level = '良好'
        elif condition_score >= 10:
            condition_level = '一般'
        else:
            condition_level = '较差'
        
        return {
            'condition_score': condition_score,
            'condition_level': condition_level,
            'verification_points': verification_points,
            'suggestion': f'根据分析，商品成色为{condition_level}，建议{["要求卖家提供更多细节照片", "要求卖家详细说明使用情况", "可以适当议价", "建议谨慎考虑"][min(condition_score // 10, 3)]}'
        }

    @staticmethod
    def authenticity_check(product_data: Dict) -> Dict:
        """真伪鉴别（模拟）"""
        title = product_data.get('title', '')
        description = product_data.get('description', '')
        price = product_data.get('price', 0)
        original_price = product_data.get('original_price', 0)
        
        authenticity_score = 80
        warnings = []
        suggestions = []
        
        # 检测可疑词汇
        suspicious_words = ['高仿', '复刻', '1:1', '原单', '尾单', '代购', '海外代购']
        content = title + ' ' + description
        for word in suspicious_words:
            if word in content:
                authenticity_score -= 20
                warnings.append(f'检测到可疑词汇: "{word}"')
        
        # 价格分析
        if original_price and price:
            ratio = float(price) / float(original_price)
            if ratio < 0.2:
                authenticity_score -= 15
                warnings.append('价格过低，可能存在假货风险')
        
        # 品牌检测
        brands = ['苹果', '华为', '小米', '耐克', '阿迪达斯', 'LV', 'Gucci', 'Chanel']
        for brand in brands:
            if brand in title:
                suggestions.append(f'检测到品牌商品，建议核实购买渠道和发票')
                break
        
        # 真伪等级
        if authenticity_score >= 80:
            authenticity_level = '真品可能性高'
        elif authenticity_score >= 60:
            authenticity_level = '需要进一步核实'
        else:
            authenticity_level = '存在假货风险'
        
        return {
            'authenticity_score': authenticity_score,
            'authenticity_level': authenticity_level,
            'warnings': warnings,
            'suggestions': suggestions
        }

    @staticmethod
    def supply_demand_matching(user_needs: Dict, available_products: List[Dict]) -> List[Dict]:
        """供需精准匹配"""
        matched_products = []
        
        for product in available_products:
            match_score = 0
            
            # 价格匹配
            if user_needs.get('min_price') and product.get('price'):
                if product['price'] >= user_needs['min_price']:
                    match_score += 20
            
            if user_needs.get('max_price') and product.get('price'):
                if product['price'] <= user_needs['max_price']:
                    match_score += 20
            
            # 分类匹配
            if user_needs.get('category_id') and product.get('category_id'):
                if product['category_id'] == user_needs['category_id']:
                    match_score += 30
            
            # 关键词匹配
            if user_needs.get('keywords'):
                keywords = user_needs['keywords'].lower()
                product_text = (product.get('title', '') + ' ' + product.get('description', '')).lower()
                if keywords in product_text:
                    match_score += 15
            
            # 地点匹配
            if user_needs.get('location') and product.get('location'):
                if user_needs['location'] in product['location']:
                    match_score += 15
            
            if match_score > 0:
                product['match_score'] = match_score
                matched_products.append(product)
        
        # 按匹配度排序
        matched_products.sort(key=lambda x: x['match_score'], reverse=True)
        
        return matched_products[:10]

    @staticmethod
    def web_search(query: str, max_results: int = 3) -> List[Dict]:
        """联网搜索"""
        if not DDGS_AVAILABLE:
            return []
        try:
            with DDGS() as ddgs:
                results = ddgs.text(query, max_results=max_results)
                return [
                    {
                        'title': r.get('title', ''),
                        'href': r.get('href', ''),
                        'body': r.get('body', '')
                    }
                    for r in results
                ]
        except Exception:
            return []

    @staticmethod
    def chat_assistant(user_message: str, context: Dict = None, conversation_history: List[Dict] = None, user_info: Dict = None) -> str:
        """智能聊天助手 - 使用AI大模型"""
        # 构建用户信息上下文
        user_context = ""
        if user_info:
            if user_info.get('logged_in'):
                user_context = f"\n\n[当前用户信息]：\n- 用户已登录\n- 用户名：{user_info.get('username', '')}\n- 用户ID：{user_info.get('user_id', '')}"
            else:
                user_context = "\n\n[当前用户信息]：\n- 用户未登录"
        
        full_system_prompt = SYSTEM_PROMPT + user_context
        
        # 如果配置了API Key，使用真正的AI模型
        if SILICONFLOW_API_KEY and SILICONFLOW_API_KEY != "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx":
            try:
                # 构建消息历史
                messages = [{"role": "system", "content": full_system_prompt}]
                
                # 添加对话历史
                if conversation_history:
                    for msg in conversation_history[-10:]:  # 只保留最近10条对话
                        messages.append(msg)
                
                # 添加当前用户消息
                messages.append({"role": "user", "content": user_message})
                
                # 调用 SiliconFlow API
                headers = {
                    "Authorization": f"Bearer {SILICONFLOW_API_KEY}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "model": "Qwen/Qwen2.5-7B-Instruct",  # 使用免费模型
                    "messages": messages,
                    "stream": False,
                    "temperature": 0.7,
                    "max_tokens": 2000
                }
                
                response = requests.post(
                    SILICONFLOW_API_URL,
                    headers=headers,
                    json=payload,
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result['choices'][0]['message']['content']
                else:
                    print(f"API调用失败: {response.status_code} - {response.text}")
                    # API调用失败，使用模板作为后备
                    return AIService._template_chat(user_message)
                    
            except Exception as e:
                print(f"AI服务调用异常: {str(e)}")
                # 异常时使用模板后备
                return AIService._template_chat(user_message)
        else:
            # 没有配置API Key，使用模板系统
            return AIService._template_chat(user_message)
    
    @staticmethod
    def _template_chat(user_message: str) -> str:
        """模板匹配聊天（后备方案）"""
        message = user_message.lower()
        
        # 问候
        if any(word in message for word in ['你好', '您好', 'hi', 'hello', '嗨', '哈喽', '早上好', '下午好', '晚上好']):
            return random.choice(CHAT_TEMPLATES['greeting'])
        
        # 价格询问
        if any(word in message for word in ['价格', '多少钱', '贵', '便宜', '多少钱', '划算', '性价比', '价位']):
            return random.choice(CHAT_TEMPLATES['price_inquiry'])
        
        # 质量询问
        if any(word in message for word in ['质量', '成色', '怎么样', '好不好', '如何', '怎么样', '靠谱', '可靠']):
            return random.choice(CHAT_TEMPLATES['quality_check'])
        
        # 交易方式
        if any(word in message for word in ['怎么交易', '怎么买', '怎么卖', '交易方式', '如何交易', '交易流程', '买卖']):
            return random.choice(CHAT_TEMPLATES['delivery'])
        
        # 支付方式
        if any(word in message for word in ['怎么支付', '支付方式', '付款', '如何支付', '付款方式', '怎么付钱']):
            return random.choice(CHAT_TEMPLATES['payment'])
        
        # 发货相关
        if any(word in message for word in ['发货', '怎么发货', '如何发货', '配送', '物流']):
            return random.choice(CHAT_TEMPLATES['delivery'])
        
        # 运费相关
        if any(word in message for word in ['运费', '运费谁出', '运费多少', '邮费', '快递费']):
            return random.choice(CHAT_TEMPLATES['shipping'])
        
        # 联系卖家
        if any(word in message for word in ['联系卖家', '怎么联系', '如何联系', '沟通', '私信', '聊天']):
            return random.choice(CHAT_TEMPLATES['contact_seller'])
        
        # 退换货
        if any(word in message for word in ['退换货', '退货', '换货', '退', '换', '售后']):
            return random.choice(CHAT_TEMPLATES['returns'])
        
        # 交易安全
        if any(word in message for word in ['安全', '交易安全', '安全吗', '防骗', '诈骗', '风险', '保障']):
            return random.choice(CHAT_TEMPLATES['security'])
        
        # 发布商品
        if any(word in message for word in ['发布', '怎么发布', '如何发布', '上架', '卖东西', '发布商品']):
            return random.choice(CHAT_TEMPLATES['listing'])
        
        # 订单相关
        if any(word in message for word in ['订单', '我的订单', '订单状态', '查订单', '订单信息']):
            return random.choice(CHAT_TEMPLATES['orders'])
        
        # 个人中心
        if any(word in message for word in ['个人中心', '我的', '账户', '个人信息', '资料']):
            return random.choice(CHAT_TEMPLATES['profile'])
        
        # 搜索相关
        if any(word in message for word in ['搜索', '怎么搜索', '找商品', '搜索商品', '查找']):
            return random.choice(CHAT_TEMPLATES['search'])
        
        # 交易流程
        if any(word in message for word in ['流程', '交易流程', '步骤', '操作']):
            return '平台交易流程：1.浏览商品；2.下单购买；3.付款到平台；4.卖家发货；5.买家确认收货；6.平台打款给卖家。建议使用平台担保交易。'
        
        # 校园相关
        if any(word in message for word in ['校园', '学校', '大学生', '同学', '校友']):
            return '我们是专门服务于大学生的二手交易平台，支持校园内交易和快递配送。交易安全有保障，欢迎使用！'
        
        # 二手商品
        if any(word in message for word in ['二手', '闲置', '转让', '出售', '求购']):
            return '我们平台专注于二手商品交易，支持各种品类。发布商品简单快捷，交易安全有保障。'
        
        # 商品咨询
        if any(word in message for word in ['商品', '物品', '东西', '物品信息']):
            return '您可以通过搜索功能查找感兴趣的商品，也可以在商品详情页查看详细信息并联系卖家。'
        
        # 感谢
        if any(word in message for word in ['谢谢', '感谢', '辛苦了', '多谢']):
            return random.choice(['不客气！很高兴能帮到您。', '不用谢，有问题随时来找我。', '感谢您的使用！'])
        
        # 再见
        if any(word in message for word in ['再见', '拜拜', '再见了', '下次见']):
            return random.choice(['再见！欢迎下次再来。', '拜拜，祝您交易愉快！', '期待下次为您服务。'])
        
        return random.choice(CHAT_TEMPLATES['default'])

    @staticmethod
    def logistics_planning(seller_location: str, buyer_location: str, product_size: str = 'medium') -> Dict:
        """物流规划"""
        distance = random.randint(5, 50)
        
        # 物流方式建议
        if distance <= 10:
            logistics_method = '自提'
            estimated_time = '当天'
            cost = 0
        elif distance <= 30:
            logistics_method = '同城配送'
            estimated_time = '1-2天'
            cost = random.randint(10, 20)
        else:
            logistics_method = '快递'
            estimated_time = '2-4天'
            cost = random.randint(15, 30)
        
        # 包装建议
        packaging_suggestions = {
            'small': '建议使用气泡袋包装',
            'medium': '建议使用纸箱加填充物',
            'large': '建议使用加固纸箱，注意防震'
        }
        
        return {
            'distance': distance,
            'logistics_method': logistics_method,
            'estimated_time': estimated_time,
            'cost': cost,
            'packaging_suggestion': packaging_suggestions.get(product_size, '建议使用适当包装'),
            'suggestions': [
                '建议拍摄发货视频',
                '购买运费险',
                '保留快递单号'
            ]
        }

    @staticmethod
    def textbook_optimization(product_data: Dict) -> Dict:
        """教材资料专项优化"""
        title = product_data.get('title', '')
        description = product_data.get('description', '')
        
        optimizations = []
        suggestions = []
        
        # 检测教材类型
        for textbook, keywords in TEXTBOOK_KEYWORDS.items():
            if textbook in title:
                optimizations.append(f'检测到{textbook}相关教材')
                
                # 检查是否包含关键信息
                for keyword in keywords:
                    if keyword not in description:
                        suggestions.append(f'建议补充{keyword}信息')
                
                break
        
        # 版本建议
        if '版' not in title and '版' not in description:
            suggestions.append('建议标注教材版本信息')
        
        # 适用对象
        if '适用' not in description:
            suggestions.append('建议说明适用年级或专业')
        
        # 配套资料
        if '笔记' not in description and '习题' not in description:
            suggestions.append('如包含笔记或习题，建议特别说明')
        
        return {
            'textbook_type': optimizations[0] if optimizations else '普通书籍',
            'optimizations': optimizations,
            'suggestions': suggestions,
            'enhanced_description': f"{description}\n\n【教材信息】{', '.join(optimizations)}\n【建议】{', '.join(suggestions)}" if suggestions else description
        }

    @staticmethod
    def idle_management(user_products: List[Dict]) -> Dict:
        """闲置管理"""
        idle_items = []
        suggestions = []
        
        for product in user_products:
            if product.get('status') == 'available':
                days_since_posted = (datetime.now() - product.get('created_at', datetime.now())).days
                
                if days_since_posted > 30:
                    idle_items.append({
                        'product': product,
                        'idle_days': days_since_posted,
                        'action': '建议降价'
                    })
                    suggestions.append(f'商品"{product.get("title")}"已闲置{days_since_posted}天，建议降价或优化描述')
                elif days_since_posted > 14:
                    idle_items.append({
                        'product': product,
                        'idle_days': days_since_posted,
                        'action': '建议优化'
                    })
                    suggestions.append(f'商品"{product.get("title")}"已闲置{days_since_posted}天，建议优化描述或图片')
        
        return {
            'idle_items': idle_items,
            'suggestions': suggestions,
            'total_idle_count': len(idle_items)
        }

    @staticmethod
    def campus_qa(question: str, category: str = None) -> Dict:
        """校园答疑"""
        question_lower = question.lower()
        
        # 常见问题库
        qa_database = {
            '交易': {
                '如何交易': '可以通过平台担保交易或当面交易，建议优先选择平台交易以保障权益。',
                '交易安全': '建议使用平台担保交易，不要私下转账，交易前仔细检查商品。',
                '退换货': '二手商品一般不支持退换货，建议交易前仔细确认商品状态。'
            },
            '物流': {
                '如何发货': '可以选择快递或同城配送，建议购买运费险。',
                '运费谁出': '一般由买家承担运费，也可以协商由卖家承担。',
                '配送时间': '同城1-2天，异地2-4天，具体看物流公司。'
            },
            '支付': {
                '如何支付': '可以通过平台支付或当面交易，建议优先选择平台支付。',
                '支付安全': '平台支付有担保，建议不要私下转账。',
                '退款流程': '如需退款，联系客服处理，一般1-3个工作日到账。'
            },
            '其他': {
                '如何联系卖家': '可以通过平台聊天功能联系卖家，也可以查看卖家联系方式。',
                '如何评价': '交易完成后可以在订单页面进行评价。',
                '如何投诉': '如有问题，可以在订单页面申请售后或联系客服。'
            }
        }
        
        # 查找答案
        answer = None
        for cat, questions in qa_database.items():
            if category and category != cat:
                continue
            for q, a in questions.items():
                if q in question_lower or any(word in question_lower for word in q.split('、')):
                    answer = a
                    break
            if answer:
                break
        
        if not answer:
            answer = '抱歉，我没有找到相关答案。您可以联系客服获取更多帮助。'
        
        return {
            'question': question,
            'answer': answer,
            'related_questions': list(qa_database.get(category, {}).keys())[:3] if category else []
        }

    @staticmethod
    def operation_inspection(products: List[Dict], orders: List[Dict], users: List[Dict]) -> Dict:
        """运营巡检"""
        inspection_report = {
            'total_products': len(products),
            'total_orders': len(orders),
            'total_users': len(users),
            'issues': [],
            'suggestions': []
        }
        
        # 商品巡检
        available_products = [p for p in products if p.get('status') == 'available']
        if len(available_products) > len(products) * 0.7:
            inspection_report['suggestions'].append('在售商品比例较高，建议加强推广')
        
        # 订单巡检
        pending_orders = [o for o in orders if o.get('status') == 'pending']
        if len(pending_orders) > 0:
            inspection_report['issues'].append(f'有{len(pending_orders)}个待处理订单，请及时处理')
        
        # 用户巡检
        active_users = [u for u in users if u.get('last_login', datetime.now()) > datetime.now() - timedelta(days=7)]
        if len(active_users) < len(users) * 0.3:
            inspection_report['suggestions'].append('活跃用户比例较低，建议开展活动提升用户活跃度')
        
        return inspection_report

    @staticmethod
    def data_analysis(products: List[Dict], orders: List[Dict]) -> Dict:
        """数据分析"""
        analysis = {
            'product_analysis': {},
            'order_analysis': {},
            'trends': {}
        }
        
        # 商品分析
        if products:
            total_price = sum(p.get('price', 0) for p in products)
            avg_price = total_price / len(products)
            
            category_count = {}
            for p in products:
                cat = p.get('category_name', '其他')
                category_count[cat] = category_count.get(cat, 0) + 1
            
            analysis['product_analysis'] = {
                'total_count': len(products),
                'avg_price': round(avg_price, 2),
                'category_distribution': category_count
            }
        
        # 订单分析
        if orders:
            total_amount = sum(o.get('price', 0) for o in orders)
            avg_amount = total_amount / len(orders) if orders else 0
            
            status_count = {}
            for o in orders:
                status = o.get('status', 'unknown')
                status_count[status] = status_count.get(status, 0) + 1
            
            analysis['order_analysis'] = {
                'total_count': len(orders),
                'total_amount': round(total_amount, 2),
                'avg_amount': round(avg_amount, 2),
                'status_distribution': status_count
            }
        
        return analysis

# 测试示例
if __name__ == '__main__':
    ai = AIService()
    
    # 测试描述生成
    desc = ai.generate_description('iPhone 14 Pro', '数码产品', '手机')
    print('AI生成描述:', desc)
    
    # 测试价格建议
    price = ai.suggest_price(8999, '数码产品', '手机', 'like_new')
    print('AI价格建议:', price)
    
    # 测试反诈检测
    fraud = ai.fraud_detection({'title': 'iPhone 14 Pro', 'description': '先付款后发货', 'price': 100, 'original_price': 8999})
    print('反诈检测:', fraud)
    
    # 测试聊天助手
    chat = ai.chat_assistant('你好')
    print('聊天助手:', chat)