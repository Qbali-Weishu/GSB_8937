import re
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from enum import Enum


class SensitiveCategory(Enum):
    AMOUNT = "金额"
    DEADLINE = "期限"
    LIABILITY = "违约责任"
    RIGHTS = "权利义务"
    PAYMENT = "付款方式"
    TERMINATION = "解除终止"
    WARRANTY = "保证担保"
    CONFIDENTIAL = "保密条款"


@dataclass
class SensitiveTerm:
    category: SensitiveCategory
    text: str
    position: int
    matched_pattern: str


class SensitiveTermDetector:
    def __init__(self):
        self.patterns = self._build_patterns()
    
    def _build_patterns(self) -> Dict[SensitiveCategory, List[str]]:
        return {
            SensitiveCategory.AMOUNT: [
                r'[￥¥$€£]\s*[\d,]+\.?\d*',
                r'[\d,]+\.?\d*\s*[元万仟佰拾亿角分圆]',
                r'人民币\s*[\d,]+\.?\d*\s*[元万仟佰拾亿角分圆]?',
                r'金额\s*[：:]\s*[￥¥]?\s*[\d,]+\.?\d*\s*[元万]?',
                r'价款\s*[：:]\s*[￥¥]?\s*[\d,]+\.?\d*\s*[元万]?',
                r'总金额\s*[：:]\s*[￥¥]?\s*[\d,]+\.?\d*\s*[元万]?',
                r'单价\s*[：:]\s*[￥¥]?\s*[\d,]+\.?\d*\s*[元万]?',
                r'定金\s*[：:]\s*[￥¥]?\s*[\d,]+\.?\d*\s*[元万]?',
                r'违约金\s*[：:]\s*[￥¥]?\s*[\d,]+\.?\d*\s*[元万]?',
                r'赔偿金\s*[：:]\s*[￥¥]?\s*[\d,]+\.?\d*\s*[元万]?',
            ],
            
            SensitiveCategory.DEADLINE: [
                r'\d{4}年\d{1,2}月\d{1,2}日',
                r'\d{4}/\d{1,2}/\d{1,2}',
                r'\d{4}-\d{1,2}-\d{1,2}',
                r'\d{1,2}年\d{1,2}月',
                r'\d{1,2}\s*[天日周月年]\s*[内内期限期]',
                r'[本合同协议]\s*有效期\s*[：:]\s*.*?\d{1,4}\s*[年日月]',
                r'履行期限\s*[：:]\s*.*?\d{1,4}\s*[年日月]',
                r'交付期限\s*[：:]\s*.*?\d{1,4}\s*[年日月]',
                r'付款期限\s*[：:]\s*.*?\d{1,4}\s*[年日月]',
                r'自[本合同协议签订生效之日起起]\s*\d{1,4}\s*[年日月天周]',
                r'于\s*\d{4}年\d{1,2}月\d{1,2}日\s*前',
            ],
            
            SensitiveCategory.LIABILITY: [
                r'违约责任',
                r'违约方',
                r'违约金',
                r'赔偿金',
                r'损害赔偿',
                r'迟延履行',
                r'逾期',
                r'滞纳金',
                r'缔约过失',
                r'根本违约',
                r'预期违约',
                r'不可抗力.*?责任',
                r'免责条款',
                r'责任限制',
                r'连带责任',
                r'补充责任',
            ],
            
            SensitiveCategory.RIGHTS: [
                r'权利义务',
                r'甲方.*?义务',
                r'乙方.*?义务',
                r'甲方.*?权利',
                r'乙方.*?权利',
                r'双方.*?权利',
                r'双方.*?义务',
                r'各方.*?权利',
                r'各方.*?义务',
            ],
            
            SensitiveCategory.PAYMENT: [
                r'付款方式',
                r'支付方式',
                r'分期付款',
                r'一次性付款',
                r'预付款',
                r'首付款',
                r'尾款',
                r'结算方式',
                r'银行转账',
                r'现金支付',
                r'承兑汇票',
                r'信用证',
            ],
            
            SensitiveCategory.TERMINATION: [
                r'解除合同',
                r'终止合同',
                r'合同解除',
                r'合同终止',
                r'解除权',
                r'终止权',
                r'提前解除',
                r'提前终止',
                r'解除条件',
                r'终止条件',
                r'不可抗力.*?解除',
                r'不可抗力.*?终止',
            ],
            
            SensitiveCategory.WARRANTY: [
                r'保证',
                r'担保',
                r'抵押',
                r'质押',
                r'留置',
                r'定金',
                r'保证人',
                r'担保人',
                r'担保方',
                r'保证期间',
                r'担保范围',
                r'连带责任保证',
                r'一般保证',
            ],
            
            SensitiveCategory.CONFIDENTIAL: [
                r'保密',
                r'保密条款',
                r'保密义务',
                r'保密期限',
                r'保密范围',
                r'商业秘密',
                r'技术秘密',
                r'保密协议',
                r'竞业限制',
                r'不披露',
            ],
        }
    
    def detect(self, text: str) -> List[SensitiveTerm]:
        sensitive_terms = []
        
        for category, patterns in self.patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    term = SensitiveTerm(
                        category=category,
                        text=match.group(),
                        position=match.start(),
                        matched_pattern=pattern
                    )
                    sensitive_terms.append(term)
        
        seen = set()
        unique_terms = []
        for term in sensitive_terms:
            key = (term.category, term.text, term.position)
            if key not in seen:
                seen.add(key)
                unique_terms.append(term)
        
        return sorted(unique_terms, key=lambda x: x.position)
    
    def detect_in_comparison_result(
        self, 
        comparison_result: Dict[str, Any]
    ) -> Tuple[List[SensitiveTerm], List[SensitiveTerm]]:
        old_terms = []
        new_terms = []
        
        if comparison_result.get('old_text'):
            old_terms = self.detect(comparison_result['old_text'])
        
        if comparison_result.get('new_text'):
            new_terms = self.detect(comparison_result['new_text'])
        
        return old_terms, new_terms
    
    def get_category_description(self, category: SensitiveCategory) -> str:
        descriptions = {
            SensitiveCategory.AMOUNT: "涉及合同金额、价款、费用等金钱相关的条款",
            SensitiveCategory.DEADLINE: "涉及时间期限、履行期限、有效期等时间相关的条款",
            SensitiveCategory.LIABILITY: "涉及违约责任、赔偿责任、免责等责任相关的条款",
            SensitiveCategory.RIGHTS: "涉及各方权利义务分配的条款",
            SensitiveCategory.PAYMENT: "涉及付款方式、支付条件等付款相关的条款",
            SensitiveCategory.TERMINATION: "涉及合同解除、终止条件等条款",
            SensitiveCategory.WARRANTY: "涉及保证、担保、抵押等担保相关的条款",
            SensitiveCategory.CONFIDENTIAL: "涉及保密义务、竞业限制等保密相关的条款",
        }
        return descriptions.get(category, "")
    
    def is_sensitive_modification(
        self, 
        old_terms: List[SensitiveTerm], 
        new_terms: List[SensitiveTerm]
    ) -> bool:
        if not old_terms and not new_terms:
            return False
        
        old_categories = set(t.category for t in old_terms)
        new_categories = set(t.category for t in new_terms)
        
        if old_categories != new_categories:
            return True
        
        if len(old_terms) != len(new_terms):
            return True
        
        for cat in old_categories:
            old_texts = [t.text for t in old_terms if t.category == cat]
            new_texts = [t.text for t in new_terms if t.category == cat]
            
            if set(old_texts) != set(new_texts):
                return True
        
        return False
