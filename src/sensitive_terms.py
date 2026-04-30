import os
import re
import json
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass, field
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
    DISPUTE = "争议解决"
    INTELLECTUAL = "知识产权"


@dataclass
class SensitiveTerm:
    category: str
    text: str
    position: int
    matched_pattern: str
    priority: int = 2
    description: str = ""


@dataclass
class PatternRule:
    category: str
    pattern_type: str
    pattern: str
    keywords: List[str] = field(default_factory=list)
    description: str = ""


class SensitiveTermDetector:
    def __init__(self, config_path: Optional[str] = None):
        self.rules: List[PatternRule] = []
        self.category_descriptions: Dict[str, str] = {}
        self.category_priorities: Dict[str, int] = {}
        self.settings: Dict[str, Any] = {
            "ignore_punctuation": True,
            "ignore_whitespace": True,
            "case_sensitive": False,
            "min_match_length": 2
        }
        
        if config_path and os.path.exists(config_path):
            self._load_config(config_path)
        else:
            default_config = self._get_default_config_path()
            if default_config and os.path.exists(default_config):
                self._load_config(default_config)
            else:
                self._load_default_rules()
    
    def _get_default_config_path(self) -> Optional[str]:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        config_path = os.path.join(project_root, "config", "sensitive_rules.json")
        return config_path
    
    def _load_config(self, config_path: str):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            if "settings" in config:
                self.settings.update(config["settings"])
            
            if "rules" in config:
                for rule_config in config["rules"]:
                    category = rule_config.get("category", "")
                    description = rule_config.get("description", "")
                    priority = rule_config.get("priority", 2)
                    
                    self.category_descriptions[category] = description
                    self.category_priorities[category] = priority
                    
                    for pattern_config in rule_config.get("patterns", []):
                        pattern_type = pattern_config.get("type", "regex")
                        if pattern_type == "keyword":
                            keywords = pattern_config.get("keywords", [])
                            if keywords:
                                rule = PatternRule(
                                    category=category,
                                    pattern_type="keyword",
                                    pattern="",
                                    keywords=keywords,
                                    description=pattern_config.get("description", "")
                                )
                                self.rules.append(rule)
                        else:
                            pattern = pattern_config.get("pattern", "")
                            if pattern:
                                rule = PatternRule(
                                    category=category,
                                    pattern_type=pattern_type,
                                    pattern=pattern,
                                    description=pattern_config.get("description", "")
                                )
                                self.rules.append(rule)
        except Exception as e:
            print(f"Warning: Failed to load config from {config_path}: {e}")
            self._load_default_rules()
    
    def _load_default_rules(self):
        default_rules = [
            {
                "category": "金额",
                "description": "涉及合同金额、价款、费用等金钱相关的条款",
                "priority": 1,
                "patterns": [
                    {"type": "regex", "pattern": r"[￥¥$€£]\s*[\d,]+\.?\d*", "description": "货币符号开头的金额"},
                    {"type": "regex", "pattern": r"[\d,]+\.?\d*\s*[元万仟佰拾亿角分圆]", "description": "数字+中文单位的金额"},
                    {"type": "regex", "pattern": r"人民币\s*[\d,]+\.?\d*\s*[元万仟佰拾亿角分圆]?", "description": "人民币开头的金额"},
                    {"type": "keyword", "keywords": ["金额", "价款", "总金额", "单价", "定金", "违约金", "赔偿金", "费用", "货款", "报酬", "服务费", "咨询费"], "description": "金额相关关键词"},
                ]
            },
            {
                "category": "期限",
                "description": "涉及时间期限、履行期限、有效期等时间相关的条款",
                "priority": 1,
                "patterns": [
                    {"type": "regex", "pattern": r"\d{4}年\d{1,2}月\d{1,2}日", "description": "完整日期格式"},
                    {"type": "regex", "pattern": r"\d{4}/\d{1,2}/\d{1,2}", "description": "斜杠分隔的日期"},
                    {"type": "regex", "pattern": r"\d{4}-\d{1,2}-\d{1,2}", "description": "横杠分隔的日期"},
                    {"type": "keyword", "keywords": ["有效期", "履行期限", "交付期限", "付款期限", "工期", "期限", "截止", "截至", "到期", "届满", "提前", "顺延", "年月日", "天", "周", "月", "年"], "description": "期限相关关键词"},
                ]
            },
            {
                "category": "违约责任",
                "description": "涉及违约责任、赔偿责任、免责等责任相关的条款",
                "priority": 1,
                "patterns": [
                    {"type": "keyword", "keywords": ["违约责任", "违约方", "违约金", "赔偿金", "损害赔偿", "迟延履行", "逾期", "滞纳金", "缔约过失", "根本违约", "预期违约", "不可抗力", "免责条款", "责任限制", "连带责任", "补充责任"], "description": "违约责任相关关键词"},
                ]
            },
            {
                "category": "权利义务",
                "description": "涉及各方权利义务分配的条款",
                "priority": 2,
                "patterns": [
                    {"type": "keyword", "keywords": ["权利义务", "甲方义务", "乙方义务", "甲方权利", "乙方权利", "双方权利", "双方义务", "各方权利", "各方义务", "有权", "义务", "责任", "职责"], "description": "权利义务相关关键词"},
                ]
            },
            {
                "category": "付款方式",
                "description": "涉及付款方式、支付条件等付款相关的条款",
                "priority": 2,
                "patterns": [
                    {"type": "keyword", "keywords": ["付款方式", "支付方式", "分期付款", "一次性付款", "预付款", "首付款", "尾款", "结算方式", "银行转账", "现金支付", "承兑汇票", "信用证"], "description": "付款方式相关关键词"},
                ]
            },
            {
                "category": "解除终止",
                "description": "涉及合同解除、终止条件等条款",
                "priority": 2,
                "patterns": [
                    {"type": "keyword", "keywords": ["解除合同", "终止合同", "合同解除", "合同终止", "解除权", "终止权", "提前解除", "提前终止", "解除条件", "终止条件", "解除", "终止"], "description": "解除终止相关关键词"},
                ]
            },
            {
                "category": "保证担保",
                "description": "涉及保证、担保、抵押等担保相关的条款",
                "priority": 2,
                "patterns": [
                    {"type": "keyword", "keywords": ["保证", "担保", "抵押", "质押", "留置", "定金", "保证人", "担保人", "担保方", "保证期间", "担保范围", "连带责任保证", "一般保证"], "description": "保证担保相关关键词"},
                ]
            },
            {
                "category": "保密条款",
                "description": "涉及保密义务、竞业限制等保密相关的条款",
                "priority": 2,
                "patterns": [
                    {"type": "keyword", "keywords": ["保密", "保密条款", "保密义务", "保密期限", "保密范围", "商业秘密", "技术秘密", "保密协议", "竞业限制", "不披露"], "description": "保密相关关键词"},
                ]
            },
            {
                "category": "争议解决",
                "description": "涉及争议解决方式、管辖法院等条款",
                "priority": 2,
                "patterns": [
                    {"type": "keyword", "keywords": ["争议解决", "管辖", "法院", "仲裁", "诉讼", "协商", "调解", "人民法院", "仲裁委员会", "仲裁委"], "description": "争议解决相关关键词"},
                ]
            },
            {
                "category": "知识产权",
                "description": "涉及著作权、专利、商标等知识产权条款",
                "priority": 2,
                "patterns": [
                    {"type": "keyword", "keywords": ["知识产权", "著作权", "版权", "专利", "商标", "软件著作权", "技术秘密", "技术方案", "源代码", "文档", "所有", "归属", "使用许可"], "description": "知识产权相关关键词"},
                ]
            },
        ]
        
        for rule_config in default_rules:
            category = rule_config["category"]
            self.category_descriptions[category] = rule_config.get("description", "")
            self.category_priorities[category] = rule_config.get("priority", 2)
            
            for pattern_config in rule_config.get("patterns", []):
                if pattern_config.get("type") == "keyword":
                    rule = PatternRule(
                        category=category,
                        pattern_type="keyword",
                        pattern="",
                        keywords=pattern_config.get("keywords", []),
                        description=pattern_config.get("description", "")
                    )
                    self.rules.append(rule)
                else:
                    rule = PatternRule(
                        category=category,
                        pattern_type=pattern_config.get("type", "regex"),
                        pattern=pattern_config.get("pattern", ""),
                        description=pattern_config.get("description", "")
                    )
                    self.rules.append(rule)
    
    def _clean_text_for_matching(self, text: str) -> str:
        if self.settings.get("ignore_punctuation", True):
            text = re.sub(r'[，。、；：""\'\'（）【】《》！？,.\s]+', ' ', text)
        if self.settings.get("ignore_whitespace", True):
            text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def _match_keyword(self, text: str, keywords: List[str]) -> List[Tuple[int, str, str]]:
        matches = []
        flags = 0 if self.settings.get("case_sensitive", False) else re.IGNORECASE
        
        for keyword in keywords:
            if len(keyword) < self.settings.get("min_match_length", 2):
                continue
            
            pattern = re.escape(keyword)
            for match in re.finditer(pattern, text, flags=flags):
                matches.append((match.start(), match.group(), keyword))
        
        return matches
    
    def _match_regex(self, text: str, pattern: str) -> List[Tuple[int, str, str]]:
        matches = []
        flags = 0 if self.settings.get("case_sensitive", False) else re.IGNORECASE
        
        try:
            for match in re.finditer(pattern, text, flags=flags):
                matched_text = match.group()
                if len(matched_text) >= self.settings.get("min_match_length", 2):
                    matches.append((match.start(), matched_text, pattern))
        except re.error:
            pass
        
        return matches
    
    def detect(self, text: str) -> List[SensitiveTerm]:
        if not text:
            return []
        
        sensitive_terms = []
        
        for rule in self.rules:
            if rule.pattern_type == "keyword":
                matches = self._match_keyword(text, rule.keywords)
                for pos, matched_text, keyword in matches:
                    term = SensitiveTerm(
                        category=rule.category,
                        text=matched_text,
                        position=pos,
                        matched_pattern=f"keyword:{keyword}",
                        priority=self.category_priorities.get(rule.category, 2),
                        description=rule.description
                    )
                    sensitive_terms.append(term)
            else:
                matches = self._match_regex(text, rule.pattern)
                for pos, matched_text, pattern in matches:
                    term = SensitiveTerm(
                        category=rule.category,
                        text=matched_text,
                        position=pos,
                        matched_pattern=pattern,
                        priority=self.category_priorities.get(rule.category, 2),
                        description=rule.description
                    )
                    sensitive_terms.append(term)
        
        seen = set()
        unique_terms = []
        for term in sensitive_terms:
            key = (term.category, term.text, term.position)
            if key not in seen:
                seen.add(key)
                unique_terms.append(term)
        
        unique_terms.sort(key=lambda x: (x.priority, x.position))
        return unique_terms
    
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
    
    def get_category_description(self, category: str) -> str:
        return self.category_descriptions.get(category, "")
    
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
    
    def add_custom_rule(self, category: str, pattern: str, pattern_type: str = "regex", description: str = "", priority: int = 2):
        if pattern_type == "keyword":
            keywords = [k.strip() for k in pattern.split(",")]
            rule = PatternRule(
                category=category,
                pattern_type="keyword",
                pattern="",
                keywords=keywords,
                description=description
            )
        else:
            rule = PatternRule(
                category=category,
                pattern_type=pattern_type,
                pattern=pattern,
                description=description
            )
        
        self.rules.append(rule)
        if category not in self.category_descriptions:
            self.category_descriptions[category] = description
        if category not in self.category_priorities:
            self.category_priorities[category] = priority
