import os
import re
import json
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime


class ChangeCategory(Enum):
    AMOUNT = "金额"
    DEADLINE = "期限"
    LIABILITY = "违约责任"
    PAYMENT = "付款方式"
    CONTENT = "内容修改"
    DELETION = "条款删除"
    INSERTION = "条款新增"
    DISPUTE = "争议解决"
    INTELLECTUAL = "知识产权"


@dataclass
class ExpectedChange:
    id: int
    description: str
    category: str
    change_type: str
    old_text_pattern: str
    new_text_pattern: str
    sensitive_categories: List[str]
    location_hint: str


@dataclass
class VerificationResult:
    expected_change: ExpectedChange
    detected: bool
    matched_change: Optional[Dict[str, Any]]
    match_score: float
    matched_old_text: Optional[str]
    matched_new_text: Optional[str]
    details: str


class ChangeVerifier:
    def __init__(self):
        self.expected_changes: List[ExpectedChange] = []
        self._load_standard_test_changes()
    
    def _load_standard_test_changes(self):
        self.expected_changes = [
            ExpectedChange(
                id=1,
                description="删除系统集成模块条款",
                category="条款删除",
                change_type="deleted",
                old_text_pattern="系统集成模块",
                new_text_pattern="",
                sensitive_categories=["权利义务"],
                location_hint="第二条 项目内容"
            ),
            ExpectedChange(
                id=2,
                description="合同总金额修改：50万→45万",
                category="金额",
                change_type="modified",
                old_text_pattern="500,?000元",
                new_text_pattern="450,?000元",
                sensitive_categories=["金额"],
                location_hint="第三条 合同金额"
            ),
            ExpectedChange(
                id=3,
                description="预付款金额：15万→13.5万（总金额减少连锁）",
                category="金额",
                change_type="modified",
                old_text_pattern="合同签订后.*?150,?000元 整",
                new_text_pattern="合同签订后.*?135,?000元 整",
                sensitive_categories=["金额", "付款方式"],
                location_hint="第三条 付款方式-预付款"
            ),
            ExpectedChange(
                id=4,
                description="第二期付款金额：15万→13.5万",
                category="金额",
                change_type="modified",
                old_text_pattern="需求确认.*?150,?000元 整",
                new_text_pattern="需求确认.*?135,?000元 整",
                sensitive_categories=["金额", "付款方式"],
                location_hint="第三条 付款方式-第二期"
            ),
            ExpectedChange(
                id=5,
                description="第三期付款金额：15万→13.5万",
                category="金额",
                change_type="modified",
                old_text_pattern="验收测试后.*?150,?000元 整",
                new_text_pattern="验收测试后.*?135,?000元 整",
                sensitive_categories=["金额", "付款方式"],
                location_hint="第三条 付款方式-第三期"
            ),
            ExpectedChange(
                id=6,
                description="系统设计开发期限：3个月→5个月",
                category="期限",
                change_type="modified",
                old_text_pattern="需求确认后3个月内完成",
                new_text_pattern="需求确认后5个月内完成",
                sensitive_categories=["期限"],
                location_hint="第四条 项目进度-里程碑"
            ),
            ExpectedChange(
                id=7,
                description="开发周期：6个月→8个月",
                category="期限",
                change_type="modified",
                old_text_pattern="开发周期为 6个月",
                new_text_pattern="开发周期为 8个月",
                sensitive_categories=["期限"],
                location_hint="第四条 项目进度"
            ),
            ExpectedChange(
                id=8,
                description="维护服务期限：1年→6个月",
                category="期限",
                change_type="modified",
                old_text_pattern="1年的免费维护服务",
                new_text_pattern="6个月的免费维护服务",
                sensitive_categories=["期限", "权利义务"],
                location_hint="第五条 维护服务"
            ),
            ExpectedChange(
                id=9,
                description="验收时间：10工作日→15工作日",
                category="期限",
                change_type="modified",
                old_text_pattern="10个工作日内组织验收",
                new_text_pattern="15个工作日内组织验收",
                sensitive_categories=["期限"],
                location_hint="第六条 验收标准"
            ),
            ExpectedChange(
                id=10,
                description="性能指标修改：3秒/100并发→5秒/50并发",
                category="内容修改",
                change_type="modified",
                old_text_pattern="3秒.*?100并发用户",
                new_text_pattern="5秒.*?50并发用户",
                sensitive_categories=[],
                location_hint="第六条 验收标准-性能指标"
            ),
            ExpectedChange(
                id=11,
                description="甲方违约金比例：0.1‰→0.05‰",
                category="违约责任",
                change_type="modified",
                old_text_pattern="甲方未按约定.*?0\\.1‰",
                new_text_pattern="甲方未按约定.*?0\\.05‰",
                sensitive_categories=["违约责任", "金额"],
                location_hint="第七条 违约责任-甲方"
            ),
            ExpectedChange(
                id=12,
                description="乙方违约金比例：0.1‰→0.05‰",
                category="违约责任",
                change_type="modified",
                old_text_pattern="乙方未按约定.*?0\\.1‰",
                new_text_pattern="乙方未按约定.*?0\\.05‰",
                sensitive_categories=["违约责任", "金额"],
                location_hint="第七条 违约责任-乙方"
            ),
            ExpectedChange(
                id=13,
                description="解除条件修改：30日/10%→45日/5%",
                category="违约责任",
                change_type="modified",
                old_text_pattern="逾期超过30日",
                new_text_pattern="逾期超过45日",
                sensitive_categories=["违约责任"],
                location_hint="第七条 解除条件"
            ),
            ExpectedChange(
                id=14,
                description="保密期限：3年→1年",
                category="期限",
                change_type="modified",
                old_text_pattern="合同终止后 3年 内继续有效",
                new_text_pattern="合同终止后 1年 内继续有效",
                sensitive_categories=["期限", "保密条款"],
                location_hint="第八条 保密条款"
            ),
            ExpectedChange(
                id=15,
                description="知识产权归属：甲方所有→双方共同所有",
                category="知识产权",
                change_type="modified",
                old_text_pattern="软件著作权归甲方所有",
                new_text_pattern="软件著作权归双方共同所有",
                sensitive_categories=["知识产权"],
                location_hint="第九条 知识产权"
            ),
            ExpectedChange(
                id=16,
                description="尾款支付期限：6个月→12个月",
                category="期限",
                change_type="modified",
                old_text_pattern="验收合格后满6个月",
                new_text_pattern="验收合格后满12个月",
                sensitive_categories=["期限", "付款方式"],
                location_hint="第三条 付款方式-尾款"
            ),
            ExpectedChange(
                id=17,
                description="争议解决：诉讼→仲裁",
                category="争议解决",
                change_type="modified",
                old_text_pattern="人民法院",
                new_text_pattern="仲裁委员会",
                sensitive_categories=["争议解决"],
                location_hint="第十条 争议解决"
            ),
        ]
    
    def _pattern_match(self, text: Optional[str], pattern: str) -> bool:
        if not text or not pattern:
            if not pattern:
                return True
            return False
        
        try:
            flags = re.IGNORECASE | re.DOTALL
            return bool(re.search(pattern, text, flags=flags))
        except re.error:
            return pattern in (text or "")
    
    def _calculate_match_score(
        self,
        change: Dict[str, Any],
        expected: ExpectedChange
    ) -> float:
        score = 0.0
        max_score = 0.0
        
        old_text = change.get('old_text') or ""
        new_text = change.get('new_text') or ""
        
        change_type_enum = change.get('type')
        if change_type_enum:
            if hasattr(change_type_enum, 'value'):
                type_str = change_type_enum.value
            else:
                type_str = str(change_type_enum)
            
            if type_str == expected.change_type:
                score += 2.0
            max_score += 2.0
        
        old_match = False
        new_match = False
        
        if expected.old_text_pattern:
            if self._pattern_match(old_text, expected.old_text_pattern):
                score += 3.0
                old_match = True
            max_score += 3.0
        
        if expected.new_text_pattern:
            if self._pattern_match(new_text, expected.new_text_pattern):
                score += 3.0
                new_match = True
            max_score += 3.0
        
        if expected.sensitive_categories:
            old_sensitive = change.get('old_sensitive', [])
            new_sensitive = change.get('new_sensitive', [])
            if old_sensitive or new_sensitive:
                score += 1.0
            max_score += 1.0
        
        if expected.location_hint:
            if self._pattern_match(old_text, expected.location_hint) or \
               self._pattern_match(new_text, expected.location_hint):
                score += 1.0
            max_score += 1.0
        
        return score / max_score if max_score > 0 else 0.0
    
    def verify_changes(
        self,
        detected_changes: List[Dict[str, Any]],
        comparison_results: List[Dict[str, Any]]
    ) -> Tuple[List[VerificationResult], Dict[str, Any]]:
        verification_results: List[VerificationResult] = []
        matched_expected = set()
        matched_detected = set()
        
        for expected in self.expected_changes:
            best_match = None
            best_score = 0.0
            
            for idx, change in enumerate(detected_changes):
                if idx in matched_detected:
                    continue
                
                score = self._calculate_match_score(change, expected)
                
                if score > best_score and score > 0.2:
                    best_score = score
                    best_match = (idx, change)
            
            if best_match:
                idx, change = best_match
                matched_expected.add(expected.id)
                matched_detected.add(idx)
                
                result = VerificationResult(
                    expected_change=expected,
                    detected=True,
                    matched_change=change,
                    match_score=best_score,
                    matched_old_text=change.get('old_text'),
                    matched_new_text=change.get('new_text'),
                    details=f"匹配成功，置信度: {best_score:.1%}"
                )
            else:
                result = VerificationResult(
                    expected_change=expected,
                    detected=False,
                    matched_change=None,
                    match_score=0.0,
                    matched_old_text=None,
                    matched_new_text=None,
                    details="未检测到此变更"
                )
            
            verification_results.append(result)
        
        unmatched_detected = []
        for idx, change in enumerate(detected_changes):
            if idx not in matched_detected:
                old_text = change.get('old_text')
                new_text = change.get('new_text')
                
                change_type_enum = change.get('type')
                if change_type_enum and hasattr(change_type_enum, 'value'):
                    type_str = change_type_enum.value
                else:
                    type_str = str(change_type_enum)
                
                unmatched_detected.append({
                    'index': idx,
                    'change_type': type_str,
                    'old_text': old_text[:300] if old_text else None,
                    'new_text': new_text[:300] if new_text else None
                })
        
        summary = {
            'total_expected': len(self.expected_changes),
            'detected_count': len(matched_expected),
            'undetected_count': len(self.expected_changes) - len(matched_expected),
            'detection_rate': len(matched_expected) / len(self.expected_changes) if self.expected_changes else 0.0,
            'unexpected_changes': unmatched_detected,
            'verified_ids': list(matched_expected),
            'unverified_ids': [e.id for e in self.expected_changes if e.id not in matched_expected]
        }
        
        return verification_results, summary
    
    def generate_verification_report(
        self,
        verification_results: List[VerificationResult],
        summary: Dict[str, Any],
        output_path: str
    ) -> str:
        html_parts = []
        
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        detection_rate = summary.get('detection_rate', 0) * 100
        
        html_parts.append('''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>对照验证报告</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background-color: #f5f7fa;
            color: #333333;
            line-height: 1.6;
        }
        .container { 
            max-width: 1200px; 
            margin: 0 auto; 
            padding: 20px; 
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        .header h1 { font-size: 28px; margin-bottom: 10px; }
        .header .meta { font-size: 14px; opacity: 0.9; }
        
        .score-card {
            background: white;
            padding: 30px;
            border-radius: 8px;
            margin-bottom: 20px;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        .score-circle {
            width: 150px;
            height: 150px;
            border-radius: 50%;
            margin: 0 auto 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-direction: column;
            position: relative;
        }
        .score-circle.good { background: linear-gradient(135deg, #4CAF50, #8BC34A); color: white; }
        .score-circle.medium { background: linear-gradient(135deg, #FF9800, #FFC107); color: white; }
        .score-circle.poor { background: linear-gradient(135deg, #f44336, #FF5722); color: white; }
        
        .score-value { font-size: 42px; font-weight: bold; }
        .score-label { font-size: 14px; opacity: 0.9; }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        .stat-card .number { font-size: 32px; font-weight: bold; margin-bottom: 5px; }
        .stat-card .label { font-size: 14px; color: #666666; }
        .stat-card.success .number { color: #4CAF50; }
        .stat-card.warning .number { color: #FF9800; }
        .stat-card.danger .number { color: #f44336; }
        
        .section {
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            margin-bottom: 20px;
        }
        .section-header {
            background: #f8f9fa;
            padding: 15px 20px;
            border-bottom: 2px solid #e9ecef;
            font-weight: 600;
            font-size: 16px;
        }
        
        .verification-table { width: 100%; border-collapse: collapse; }
        .verification-table th {
            background: #f8f9fa;
            padding: 12px;
            text-align: left;
            font-weight: 600;
            border-bottom: 2px solid #e9ecef;
        }
        .verification-table td {
            padding: 12px;
            border-bottom: 1px solid #eeeeee;
            vertical-align: top;
        }
        
        .status-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 4px;
            font-weight: bold;
            font-size: 12px;
        }
        .status-badge.pass { background: #d4edda; color: #155724; }
        .status-badge.fail { background: #f8d7da; color: #721c24; }
        
        .category-badge {
            display: inline-block;
            padding: 2px 8px;
            background: #e3f2fd;
            color: #1976d2;
            border-radius: 4px;
            font-size: 12px;
            margin-right: 4px;
            margin-bottom: 4px;
        }
        
        .progress-bar {
            height: 8px;
            background: #e9ecef;
            border-radius: 4px;
            overflow: hidden;
            margin-top: 5px;
        }
        .progress-fill {
            height: 100%;
            border-radius: 4px;
            transition: width 0.3s ease;
        }
        .progress-fill.good { background: #4CAF50; }
        .progress-fill.medium { background: #FF9800; }
        .progress-fill.poor { background: #f44336; }
        
        .unexpected-section { margin-top: 10px; }
        .unexpected-item {
            padding: 10px;
            background: #fff3e0;
            border-left: 3px solid #ff9800;
            margin-bottom: 10px;
            border-radius: 0 4px 4px 0;
        }
        .unexpected-item pre {
            white-space: pre-wrap;
            word-break: break-all;
            font-family: inherit;
            font-size: 13px;
            color: #666;
            margin-top: 5px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 对照验证报告</h1>
            <div class="meta">生成时间: ''' + now + '''</div>
        </div>
''')
        
        score_class = "good" if detection_rate >= 80 else ("medium" if detection_rate >= 60 else "poor")
        html_parts.append(f'''
        <div class="score-card">
            <div class="score-circle {score_class}">
                <div class="score-value">{detection_rate:.0f}%</div>
                <div class="score-label">检测准确率</div>
            </div>
            <p style="color: #666;">预设修改检测完成</p>
        </div>
''')
        
        html_parts.append(f'''
        <div class="stats-grid">
            <div class="stat-card">
                <div class="number">{summary["total_expected"]}</div>
                <div class="label">预设修改总数</div>
            </div>
            <div class="stat-card success">
                <div class="number">{summary["detected_count"]}</div>
                <div class="label">已检测</div>
            </div>
            <div class="stat-card danger">
                <div class="number">{summary["undetected_count"]}</div>
                <div class="label">未检测</div>
            </div>
        </div>
''')
        
        html_parts.append('''
        <div class="section">
            <div class="section-header">
                📋 详细验证结果
            </div>
            <div style="overflow-x: auto;">
                <table class="verification-table">
                    <thead>
                        <tr>
                            <th style="width: 60px;">编号</th>
                            <th style="width: 80px;">状态</th>
                            <th>预设修改描述</th>
                            <th style="width: 120px;">类别</th>
                            <th style="width: 120px;">置信度</th>
                            <th>匹配详情</th>
                        </tr>
                    </thead>
                    <tbody>
''')
        
        for result in verification_results:
            expected = result.expected_change
            status_class = "pass" if result.detected else "fail"
            status_text = "✓ 通过" if result.detected else "✗ 未检测"
            
            categories_html = "".join([
                f'<span class="category-badge">{cat}</span>' 
                for cat in expected.sensitive_categories
            ]) or '<span class="category-badge">无</span>'
            
            progress_class = "good" if result.match_score >= 0.7 else ("medium" if result.match_score >= 0.4 else "poor")
            
            details = ""
            if result.detected and result.matched_change:
                old_text = (result.matched_old_text or "")[:100]
                new_text = (result.matched_new_text or "")[:100]
                if old_text:
                    details += f'<div style="font-size: 12px; color: #cc0000; text-decoration: line-through;">原: {old_text}{"..." if len(result.matched_old_text or "") > 100 else ""}</div>'
                if new_text:
                    details += f'<div style="font-size: 12px; color: #008800;">新: {new_text}{"..." if len(result.matched_new_text or "") > 100 else ""}</div>'
            else:
                details = f'<div style="color: #999; font-size: 12px;">{result.details}</div>'
            
            html_parts.append(f'''
                        <tr>
                            <td>{expected.id}</td>
                            <td><span class="status-badge {status_class}">{status_text}</span></td>
                            <td>
                                <div style="font-weight: 500;">{expected.description}</div>
                                <div style="font-size: 12px; color: #666; margin-top: 4px;">位置: {expected.location_hint}</div>
                            </td>
                            <td>{categories_html}</td>
                            <td>
                                <div style="font-weight: bold;">{result.match_score:.0%}</div>
                                <div class="progress-bar">
                                    <div class="progress-fill {progress_class}" style="width: {result.match_score * 100}%;"></div>
                                </div>
                            </td>
                            <td>{details}</td>
                        </tr>
''')
        
        html_parts.append('''
                    </tbody>
                </table>
            </div>
        </div>
''')
        
        unexpected = summary.get('unexpected_changes', [])
        if unexpected:
            html_parts.append(f'''
        <div class="section">
            <div class="section-header" style="background: #fff3e0; border-bottom-color: #ffcc80;">
                ⚠️ 意外检测到的变更（{len(unexpected)}项）
            </div>
            <div class="unexpected-section" style="padding: 15px;">
''')
            
            for item in unexpected:
                change_type = item.get('change_type', 'unknown')
                old_text = (item.get('old_text') or "")[:200]
                new_text = (item.get('new_text') or "")[:200]
                
                html_parts.append(f'''
                <div class="unexpected-item">
                    <div style="font-weight: bold; color: #e65100;">
                        变更类型: {change_type}
                    </div>
''')
                
                if old_text:
                    html_parts.append(f'''
                    <pre>原始: {old_text}</pre>
''')
                if new_text:
                    html_parts.append(f'''
                    <pre>修订: {new_text}</pre>
''')
                
                html_parts.append('''
                </div>
''')
            
            html_parts.append('''
            </div>
        </div>
''')
        
        html_parts.append('''
    </div>
</body>
</html>
''')
        
        final_html = "".join(html_parts)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_html)
        
        return output_path
    
    def generate_verification_json(
        self,
        verification_results: List[VerificationResult],
        summary: Dict[str, Any],
        output_path: str
    ) -> str:
        json_data = {
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "total_expected": summary.get('total_expected', 0),
                "detected_count": summary.get('detected_count', 0),
                "undetected_count": summary.get('undetected_count', 0),
                "detection_rate": summary.get('detection_rate', 0.0),
                "verified_ids": summary.get('verified_ids', []),
                "unverified_ids": summary.get('unverified_ids', []),
                "unexpected_changes_count": len(summary.get('unexpected_changes', []))
            },
            "results": []
        }
        
        for result in verification_results:
            expected = result.expected_change
            json_data["results"].append({
                "id": expected.id,
                "description": expected.description,
                "category": expected.category,
                "detected": result.detected,
                "match_score": result.match_score,
                "sensitive_categories": expected.sensitive_categories,
                "location_hint": expected.location_hint,
                "details": result.details,
                "matched_old_text": result.matched_old_text[:500] if result.matched_old_text else None,
                "matched_new_text": result.matched_new_text[:500] if result.matched_new_text else None
            })
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        
        return output_path
