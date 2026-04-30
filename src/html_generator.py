import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from .text_comparer import ChangeType
from .sensitive_terms import SensitiveTerm, SensitiveCategory


class HtmlGenerator:
    def __init__(self):
        self.colors = {
            'deleted': '#ffcccc',
            'deleted_text': '#cc0000',
            'inserted': '#ccffcc',
            'inserted_text': '#008800',
            'modified': '#fff3cc',
            'modified_text': '#cc6600',
            'sensitive_border': '#ff9900',
            'sensitive_bg': '#fff9e6',
        }
    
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
    
    def _diff_to_html(self, char_diffs: List[tuple], is_old: bool = True) -> str:
        if not char_diffs:
            return ""
        
        html_parts = []
        
        for op, text in char_diffs:
            escaped_text = self._escape_html(text)
            if op == -1:
                if is_old:
                    html_parts.append(
                        f'<span class="diff-deleted" style="background-color: {self.colors["deleted"]}; color: {self.colors["deleted_text"]}; text-decoration: line-through;">{escaped_text}</span>'
                    )
            elif op == 1:
                if not is_old:
                    html_parts.append(
                        f'<span class="diff-inserted" style="background-color: {self.colors["inserted"]}; color: {self.colors["inserted_text"]};">{escaped_text}</span>'
                    )
            else:
                html_parts.append(escaped_text)
        
        return ''.join(html_parts)
    
    def _format_change_type(self, change_type: ChangeType) -> str:
        type_labels = {
            ChangeType.UNCHANGED: ('未修改', '#666666', '#f5f5f5'),
            ChangeType.INSERTED: ('新增', self.colors['inserted_text'], self.colors['inserted']),
            ChangeType.DELETED: ('删除', self.colors['deleted_text'], self.colors['deleted']),
            ChangeType.MODIFIED: ('修改', self.colors['modified_text'], self.colors['modified']),
        }
        return type_labels.get(change_type, ('未知', '#666666', '#f5f5f5'))
    
    def _format_sensitive_categories(
        self, 
        old_terms: List[SensitiveTerm], 
        new_terms: List[SensitiveTerm]
    ) -> str:
        categories = set()
        for term in old_terms + new_terms:
            categories.add(term.category.value)
        
        if not categories:
            return ""
        
        badges = []
        for cat in sorted(categories):
            badges.append(
                f'<span class="sensitive-badge" style="display: inline-block; padding: 2px 8px; margin-right: 4px; background-color: #ff6600; color: white; border-radius: 4px; font-size: 12px; font-weight: bold;">{cat}</span>'
            )
        
        return ''.join(badges)
    
    def _generate_comparison_row(
        self, 
        result: Dict[str, Any],
        old_terms: List[SensitiveTerm],
        new_terms: List[SensitiveTerm],
        is_sensitive: bool
    ) -> str:
        change_type = result['type']
        label, color, bg_color = self._format_change_type(change_type)
        
        sensitive_style = ""
        sensitive_header = ""
        if is_sensitive:
            sensitive_style = f"border-left: 4px solid {self.colors['sensitive_border']}; background-color: {self.colors['sensitive_bg']};"
            categories_html = self._format_sensitive_categories(old_terms, new_terms)
            sensitive_header = f'<div style="margin-bottom: 8px; font-weight: bold;">⚠️ 敏感条款: {categories_html}</div>'
        
        old_text = result.get('old_text', '') or ''
        new_text = result.get('new_text', '') or ''
        char_diffs = result.get('char_diffs')
        
        old_html = ""
        new_html = ""
        
        if change_type == ChangeType.UNCHANGED:
            old_html = self._escape_html(old_text)
            new_html = self._escape_html(new_text)
        elif change_type == ChangeType.MODIFIED:
            if char_diffs:
                old_html = self._diff_to_html(char_diffs, is_old=True)
                new_html = self._diff_to_html(char_diffs, is_old=False)
            else:
                old_html = self._escape_html(old_text)
                new_html = self._escape_html(new_text)
        elif change_type == ChangeType.DELETED:
            old_html = f'<span style="background-color: {self.colors["deleted"]}; color: {self.colors["deleted_text"]}; text-decoration: line-through;">{self._escape_html(old_text)}</span>'
            new_html = '<span style="color: #999999;">（已删除）</span>'
        elif change_type == ChangeType.INSERTED:
            old_html = '<span style="color: #999999;">（新增）</span>'
            new_html = f'<span style="background-color: {self.colors["inserted"]}; color: {self.colors["inserted_text"]};">{self._escape_html(new_text)}</span>'
        
        row_html = f'''
        <tr style="{sensitive_style}">
            <td style="padding: 12px; border-bottom: 1px solid #eeeeee; vertical-align: top;">
                <span style="display: inline-block; padding: 4px 12px; background-color: {bg_color}; color: {color}; border-radius: 4px; font-weight: bold; font-size: 12px;">{label}</span>
            </td>
            <td style="padding: 12px; border-bottom: 1px solid #eeeeee; vertical-align: top; max-width: 45%;">
                {sensitive_header if sensitive_header else ''}
                <div style="line-height: 1.6; white-space: pre-wrap; word-break: break-all;">{old_html}</div>
            </td>
            <td style="padding: 12px; border-bottom: 1px solid #eeeeee; vertical-align: top; max-width: 45%;">
                {sensitive_header if sensitive_header and change_type != ChangeType.DELETED else ''}
                <div style="line-height: 1.6; white-space: pre-wrap; word-break: break-all;">{new_html}</div>
            </td>
        </tr>
        '''
        
        return row_html
    
    def generate(
        self,
        comparison_results: List[Dict[str, Any]],
        sensitive_terms_map: Dict[int, tuple],
        stats: Dict[str, int],
        old_file_name: str,
        new_file_name: str,
        output_path: str
    ) -> str:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        rows_html = ""
        sensitive_count = 0
        
        for idx, result in enumerate(comparison_results):
            old_terms, new_terms = sensitive_terms_map.get(idx, ([], []))
            is_sensitive = bool(old_terms or new_terms)
            
            if is_sensitive and result['type'] != ChangeType.UNCHANGED:
                sensitive_count += 1
            
            row_html = self._generate_comparison_row(result, old_terms, new_terms, is_sensitive)
            rows_html += row_html
        
        html_template = f'''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>合同比对报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background-color: #f5f7fa;
            color: #333333;
            line-height: 1.6;
        }}
        .container {{ 
            max-width: 1400px; 
            margin: 0 auto; 
            padding: 20px; 
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 8px;
            margin-bottom: 20px;
        }}
        .header h1 {{ font-size: 28px; margin-bottom: 10px; }}
        .header .meta {{ font-size: 14px; opacity: 0.9; }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }}
        .stat-card .number {{ font-size: 32px; font-weight: bold; margin-bottom: 5px; }}
        .stat-card .label {{ font-size: 14px; color: #666666; }}
        .stat-card.unchanged .number {{ color: #666666; }}
        .stat-card.inserted .number {{ color: {self.colors['inserted_text']}; }}
        .stat-card.deleted .number {{ color: {self.colors['deleted_text']}; }}
        .stat-card.modified .number {{ color: {self.colors['modified_text']}; }}
        .stat-card.sensitive .number {{ color: #ff6600; }}
        .legend {{
            background: white;
            padding: 15px 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }}
        .legend h3 {{ margin-bottom: 10px; font-size: 14px; color: #666666; }}
        .legend-items {{ display: flex; flex-wrap: wrap; gap: 15px; }}
        .legend-item {{ display: flex; align-items: center; gap: 8px; font-size: 13px; }}
        .legend-color {{ width: 20px; height: 20px; border-radius: 4px; }}
        .table-container {{
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }}
        table {{ width: 100%; border-collapse: collapse; }}
        th {{
            background-color: #f8f9fa;
            padding: 15px 12px;
            text-align: left;
            font-weight: 600;
            color: #333333;
            border-bottom: 2px solid #e9ecef;
        }}
        .file-info {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }}
        .file-info h3 {{ margin-bottom: 10px; color: #666666; }}
        .file-pair {{ display: flex; gap: 20px; }}
        .file-item {{ flex: 1; padding: 10px; background: #f8f9fa; border-radius: 4px; }}
        .file-item.old {{ border-left: 3px solid {self.colors['deleted_text']}; }}
        .file-item.new {{ border-left: 3px solid {self.colors['inserted_text']}; }}
        .file-label {{ font-size: 12px; color: #666666; margin-bottom: 5px; }}
        .file-name {{ font-weight: 600; word-break: break-all; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📄 合同比对报告</h1>
            <div class="meta">生成时间: {now}</div>
        </div>
        
        <div class="file-info">
            <h3>比对文件</h3>
            <div class="file-pair">
                <div class="file-item old">
                    <div class="file-label">原始合同</div>
                    <div class="file-name">{self._escape_html(old_file_name)}</div>
                </div>
                <div class="file-item new">
                    <div class="file-label">修订合同</div>
                    <div class="file-name">{self._escape_html(new_file_name)}</div>
                </div>
            </div>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card unchanged">
                <div class="number">{stats['unchanged']}</div>
                <div class="label">未修改</div>
            </div>
            <div class="stat-card inserted">
                <div class="number">{stats['inserted']}</div>
                <div class="label">新增</div>
            </div>
            <div class="stat-card deleted">
                <div class="number">{stats['deleted']}</div>
                <div class="label">删除</div>
            </div>
            <div class="stat-card modified">
                <div class="number">{stats['modified']}</div>
                <div class="label">修改</div>
            </div>
            <div class="stat-card sensitive">
                <div class="number">{sensitive_count}</div>
                <div class="label">敏感条款变更</div>
            </div>
        </div>
        
        <div class="legend">
            <h3>图例说明</h3>
            <div class="legend-items">
                <div class="legend-item">
                    <div class="legend-color" style="background-color: {self.colors['deleted']}; text-decoration: line-through;"></div>
                    <span>删除内容</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background-color: {self.colors['inserted']};"></div>
                    <span>新增内容</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background-color: {self.colors['modified']};"></div>
                    <span>修改内容</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background-color: {self.colors['sensitive_bg']}; border-left: 4px solid {self.colors['sensitive_border']};"></div>
                    <span>敏感条款</span>
                </div>
            </div>
        </div>
        
        <div class="table-container">
            <table>
                <thead>
                    <tr>
                        <th style="width: 80px;">状态</th>
                        <th>原始版本</th>
                        <th>修订版本</th>
                    </tr>
                </thead>
                <tbody>
                    {rows_html}
                </tbody>
            </table>
        </div>
    </div>
</body>
</html>
'''
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_template)
        
        return output_path
