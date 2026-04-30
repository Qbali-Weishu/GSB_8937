import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass
from .text_comparer import ChangeType
from .sensitive_terms import SensitiveTerm, SensitiveCategory


@dataclass
class ChangeSummary:
    change_type: ChangeType
    old_text: Optional[str]
    new_text: Optional[str]
    is_sensitive: bool
    sensitive_categories: List[str]
    old_sensitive_terms: List[SensitiveTerm]
    new_sensitive_terms: List[SensitiveTerm]
    similarity: float
    position: int


class SummaryGenerator:
    def __init__(self):
        self.type_labels = {
            ChangeType.INSERTED: "新增",
            ChangeType.DELETED: "删除",
            ChangeType.MODIFIED: "修改",
            ChangeType.UNCHANGED: "未修改",
        }
    
    def _truncate_text(self, text: str, max_length: int = 100) -> str:
        if not text:
            return ""
        if len(text) <= max_length:
            return text
        return text[:max_length] + "..."
    
    def generate_summary(
        self,
        comparison_results: List[Dict[str, Any]],
        sensitive_terms_map: Dict[int, tuple],
        stats: Dict[str, int]
    ) -> List[ChangeSummary]:
        summaries = []
        
        for idx, result in enumerate(comparison_results):
            change_type = result['type']
            
            if change_type == ChangeType.UNCHANGED:
                continue
            
            old_terms, new_terms = sensitive_terms_map.get(idx, ([], []))
            is_sensitive = bool(old_terms or new_terms)
            
            categories = set()
            for term in old_terms + new_terms:
                categories.add(term.category.value)
            
            summary = ChangeSummary(
                change_type=change_type,
                old_text=result.get('old_text'),
                new_text=result.get('new_text'),
                is_sensitive=is_sensitive,
                sensitive_categories=sorted(list(categories)),
                old_sensitive_terms=old_terms,
                new_sensitive_terms=new_terms,
                similarity=result.get('similarity', 0.0),
                position=idx
            )
            summaries.append(summary)
        
        return summaries
    
    def _escape_csv_field(self, text: str) -> str:
        if not text:
            return ""
        text = str(text)
        if ',' in text or '"' in text or '\n' in text:
            text = text.replace('"', '""')
            return f'"{text}"'
        return text
    
    def generate_csv(
        self,
        summaries: List[ChangeSummary],
        output_path: str
    ) -> str:
        lines = []
        
        header = [
            "序号",
            "变更类型",
            "是否敏感条款",
            "敏感类别",
            "原始内容",
            "修订内容",
            "相似度"
        ]
        lines.append(",".join(header))
        
        for idx, summary in enumerate(summaries, 1):
            row = [
                str(idx),
                self.type_labels.get(summary.change_type, "未知"),
                "是" if summary.is_sensitive else "否",
                "、".join(summary.sensitive_categories) if summary.sensitive_categories else "",
                self._escape_csv_field(self._truncate_text(summary.old_text or "", 200)),
                self._escape_csv_field(self._truncate_text(summary.new_text or "", 200)),
                f"{summary.similarity:.2%}" if summary.similarity > 0 else "N/A"
            ]
            lines.append(",".join(row))
        
        with open(output_path, 'w', encoding='utf-8-sig') as f:
            f.write('\n'.join(lines))
        
        return output_path
    
    def _escape_html(self, text: str) -> str:
        if not text:
            return ""
        return (
            text.replace('&', '&amp;')
            .replace('<', '&lt;')
            .replace('>', '&gt;')
            .replace('"', '&quot;')
            .replace("'", '&#39;')
        )
    
    def _get_type_style(self, change_type: ChangeType) -> tuple:
        if change_type == ChangeType.INSERTED:
            return ("#008800", "#ccffcc")
        elif change_type == ChangeType.DELETED:
            return ("#cc0000", "#ffcccc")
        elif change_type == ChangeType.MODIFIED:
            return ("#cc6600", "#fff3cc")
        else:
            return ("#666666", "#f5f5f5")
    
    def _build_sensitive_section(self, summaries: List[ChangeSummary], now: str) -> str:
        sensitive_changes = [s for s in summaries if s.is_sensitive]
        if not sensitive_changes:
            return ""
        
        html_parts = []
        html_parts.append('''
        <div class="section">
            <div class="section-header warning">
                ⚠️ 敏感条款变更（''')
        html_parts.append(str(len(sensitive_changes)))
        html_parts.append('''项）
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th style="width: 60px;">序号</th>
                            <th style="width: 100px;">变更类型</th>
                            <th style="width: 100px;">敏感条款</th>
                            <th style="width: 120px;">敏感类别</th>
                            <th>原始内容</th>
                            <th>修订内容</th>
                        </tr>
                    </thead>
                    <tbody>
''')
        
        for idx, summary in enumerate(sensitive_changes, 1):
            type_color, type_bg = self._get_type_style(summary.change_type)
            type_label = self.type_labels.get(summary.change_type, "未知")
            categories_html = "、".join(summary.sensitive_categories)
            old_text = self._escape_html(summary.old_text or "")
            new_text = self._escape_html(summary.new_text or "")
            
            html_parts.append('''
                        <tr style="border-left: 4px solid #ff9900; background-color: #fff9e6;">
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee; text-align: center;">''')
            html_parts.append(str(idx))
            html_parts.append('''</td>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee;">
                                <span style="display: inline-block; padding: 4px 12px; background-color: ''')
            html_parts.append(type_bg)
            html_parts.append('''; color: ''')
            html_parts.append(type_color)
            html_parts.append('''; border-radius: 4px; font-weight: bold; font-size: 12px;">''')
            html_parts.append(type_label)
            html_parts.append('''</span>
                            </td>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee;">是</td>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee;">
                                <span style="display: inline-block; padding: 2px 8px; background-color: #ff6600; color: white; border-radius: 4px; font-size: 12px; font-weight: bold;">''')
            html_parts.append(categories_html)
            html_parts.append('''</span>
                            </td>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee; max-width: 300px;">
                                <div style="white-space: pre-wrap; word-break: break-all;">''')
            html_parts.append(old_text or "-")
            html_parts.append('''</div>
                            </td>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee; max-width: 300px;">
                                <div style="white-space: pre-wrap; word-break: break-all;">''')
            html_parts.append(new_text or "-")
            html_parts.append('''</div>
                            </td>
                        </tr>
''')
        
        html_parts.append('''
                    </tbody>
                </table>
            </div>
        </div>
''')
        
        return "".join(html_parts)
    
    def _build_non_sensitive_section(self, summaries: List[ChangeSummary]) -> str:
        non_sensitive = [s for s in summaries if not s.is_sensitive]
        if not non_sensitive:
            return ""
        
        html_parts = []
        html_parts.append('''
        <div class="section">
            <div class="section-header">
                📝 一般条款变更（''')
        html_parts.append(str(len(non_sensitive)))
        html_parts.append('''项）
            </div>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th style="width: 60px;">序号</th>
                            <th style="width: 100px;">变更类型</th>
                            <th style="width: 100px;">敏感条款</th>
                            <th style="width: 120px;">敏感类别</th>
                            <th>原始内容</th>
                            <th>修订内容</th>
                        </tr>
                    </thead>
                    <tbody>
''')
        
        for idx, summary in enumerate(non_sensitive, 1):
            type_color, type_bg = self._get_type_style(summary.change_type)
            type_label = self.type_labels.get(summary.change_type, "未知")
            old_text = self._escape_html(summary.old_text or "")
            new_text = self._escape_html(summary.new_text or "")
            
            html_parts.append('''
                        <tr>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee; text-align: center;">''')
            html_parts.append(str(idx))
            html_parts.append('''</td>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee;">
                                <span style="display: inline-block; padding: 4px 12px; background-color: ''')
            html_parts.append(type_bg)
            html_parts.append('''; color: ''')
            html_parts.append(type_color)
            html_parts.append('''; border-radius: 4px; font-weight: bold; font-size: 12px;">''')
            html_parts.append(type_label)
            html_parts.append('''</span>
                            </td>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee;">否</td>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee;">-</td>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee; max-width: 300px;">
                                <div style="white-space: pre-wrap; word-break: break-all;">''')
            html_parts.append(old_text or "-")
            html_parts.append('''</div>
                            </td>
                            <td style="padding: 10px; border-bottom: 1px solid #eeeeee; max-width: 300px;">
                                <div style="white-space: pre-wrap; word-break: break-all;">''')
            html_parts.append(new_text or "-")
            html_parts.append('''</div>
                            </td>
                        </tr>
''')
        
        html_parts.append('''
                    </tbody>
                </table>
            </div>
        </div>
''')
        
        return "".join(html_parts)
    
    def generate_html_summary(
        self,
        summaries: List[ChangeSummary],
        stats: Dict[str, int],
        old_file_name: str,
        new_file_name: str,
        output_path: str
    ) -> str:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        sensitive_count = sum(1 for s in summaries if s.is_sensitive)
        
        html_parts = []
        
        html_parts.append('''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>合同变更摘要</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background-color: #f5f7fa;
            color: #333333;
            line-height: 1.6;
        }
        .container { 
            max-width: 1400px; 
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
        .stats-overview {
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        .stats-overview h3 { margin-bottom: 15px; color: #666666; }
        .stats-row { display: flex; flex-wrap: wrap; gap: 20px; }
        .stat-item { display: flex; align-items: center; gap: 10px; }
        .stat-value { font-size: 24px; font-weight: bold; }
        .stat-label { font-size: 14px; color: #666666; }
        .stat-value.inserted { color: #008800; }
        .stat-value.deleted { color: #cc0000; }
        .stat-value.modified { color: #cc6600; }
        .stat-value.sensitive { color: #ff6600; }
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
        .section-header.warning {
            background: #fff9e6;
            border-bottom: 2px solid #ffcc80;
        }
        .table-container { overflow-x: auto; }
        table { width: 100%; border-collapse: collapse; }
        th {
            background-color: #f8f9fa;
            padding: 12px;
            text-align: left;
            font-weight: 600;
            color: #333333;
            border-bottom: 2px solid #e9ecef;
        }
        td { padding: 12px; border-bottom: 1px solid #eeeeee; vertical-align: top; }
        .empty-state {
            padding: 40px;
            text-align: center;
            color: #999999;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 合同变更摘要</h1>
            <div class="meta">生成时间: ''')
        html_parts.append(now)
        html_parts.append('''</div>
        </div>
        
        <div class="stats-overview">
            <h3>变更统计概览</h3>
            <div class="stats-row">
                <div class="stat-item">
                    <span class="stat-value inserted">''')
        html_parts.append(str(stats['inserted']))
        html_parts.append('''</span>
                    <span class="stat-label">新增条款</span>
                </div>
                <div class="stat-item">
                    <span class="stat-value deleted">''')
        html_parts.append(str(stats['deleted']))
        html_parts.append('''</span>
                    <span class="stat-label">删除条款</span>
                </div>
                <div class="stat-item">
                    <span class="stat-value modified">''')
        html_parts.append(str(stats['modified']))
        html_parts.append('''</span>
                    <span class="stat-label">修改条款</span>
                </div>
                <div class="stat-item">
                    <span class="stat-value sensitive">''')
        html_parts.append(str(sensitive_count))
        html_parts.append('''</span>
                    <span class="stat-label">敏感条款变更</span>
                </div>
            </div>
        </div>
''')
        
        sensitive_section = self._build_sensitive_section(summaries, now)
        if sensitive_section:
            html_parts.append(sensitive_section)
        
        non_sensitive_section = self._build_non_sensitive_section(summaries)
        if non_sensitive_section:
            html_parts.append(non_sensitive_section)
        
        html_parts.append('''
    </div>
</body>
</html>
''')
        
        final_html = "".join(html_parts)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_html)
        
        return output_path
