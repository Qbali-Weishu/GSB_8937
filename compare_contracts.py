#!/usr/bin/env python3
import os
import sys
import argparse
from typing import Dict, List, Any, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.file_parser import FileParser
from src.text_comparer import TextComparer, ChangeType
from src.sensitive_terms import SensitiveTermDetector, SensitiveTerm
from src.html_generator import HtmlGenerator
from src.summary_generator import SummaryGenerator, ChangeSummary


def print_banner():
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    合同比对工具 v1.0                            ║
║   Contract Comparison Tool - 自动逐段比对合同差异              ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_stats(stats: Dict[str, int]):
    print("\n📊 比对统计结果:")
    print(f"   总段落数: {stats['total']}")
    print(f"   未修改: {stats['unchanged']}")
    print(f"   新增: {stats['inserted']}")
    print(f"   删除: {stats['deleted']}")
    print(f"   修改: {stats['modified']}")


def print_summary(summaries: List[ChangeSummary]):
    if not summaries:
        print("\n✅ 未发现任何变更")
        return
    
    sensitive_changes = [s for s in summaries if s.is_sensitive]
    
    print(f"\n📋 共发现 {len(summaries)} 处变更")
    if sensitive_changes:
        print(f"   ⚠️  其中 {len(sensitive_changes)} 处为敏感条款变更\n")
        print("   敏感条款变更列表:")
        for idx, s in enumerate(sensitive_changes, 1):
            categories = "、".join(s.sensitive_categories)
            type_label = {
                ChangeType.INSERTED: "新增",
                ChangeType.DELETED: "删除",
                ChangeType.MODIFIED: "修改"
            }.get(s.change_type, "未知")
            print(f"      {idx}. [{type_label}] {categories}")
    else:
        print("   ✅ 无敏感条款变更\n")


def main():
    parser = argparse.ArgumentParser(
        description="合同比对工具 - 自动逐段比对两份合同文件的差异",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python compare_contracts.py original.docx revised.docx
  python compare_contracts.py contract1.pdf contract2.pdf -o ./output
        """
    )
    
    parser.add_argument("old_file", help="原始合同文件路径 (.docx 或 .pdf)")
    parser.add_argument("new_file", help="修订合同文件路径 (.docx 或 .pdf)")
    parser.add_argument("-o", "--output", default="./output", help="输出目录路径 (默认: ./output)")
    parser.add_argument("--no-summary", action="store_true", help="不生成变更摘要文件")
    parser.add_argument("--no-csv", action="store_true", help="不生成CSV摘要文件")
    
    args = parser.parse_args()
    
    print_banner()
    
    if not os.path.exists(args.old_file):
        print(f"❌ 错误: 原始文件不存在: {args.old_file}")
        sys.exit(1)
    
    if not os.path.exists(args.new_file):
        print(f"❌ 错误: 修订文件不存在: {args.new_file}")
        sys.exit(1)
    
    old_ext = os.path.splitext(args.old_file)[1].lower()
    new_ext = os.path.splitext(args.new_file)[1].lower()
    
    if old_ext not in ['.docx', '.pdf']:
        print(f"❌ 错误: 不支持的文件格式: {old_ext}")
        sys.exit(1)
    
    if new_ext not in ['.docx', '.pdf']:
        print(f"❌ 错误: 不支持的文件格式: {new_ext}")
        sys.exit(1)
    
    os.makedirs(args.output, exist_ok=True)
    
    print(f"📂 解析文件中...")
    print(f"   原始文件: {args.old_file}")
    print(f"   修订文件: {args.new_file}")
    
    try:
        file_parser = FileParser()
        old_paragraphs = file_parser.parse(args.old_file)
        new_paragraphs = file_parser.parse(args.new_file)
        
        print(f"   ✓ 原始文件解析完成: {len(old_paragraphs)} 个段落")
        print(f"   ✓ 修订文件解析完成: {len(new_paragraphs)} 个段落")
        
    except Exception as e:
        print(f"❌ 文件解析失败: {e}")
        sys.exit(1)
    
    print(f"\n🔍 进行文本比对...")
    
    try:
        text_comparer = TextComparer()
        comparison_results = text_comparer.compare_paragraphs(old_paragraphs, new_paragraphs)
        stats = text_comparer.get_change_statistics(comparison_results)
        
        print_stats(stats)
        
    except Exception as e:
        print(f"❌ 文本比对失败: {e}")
        sys.exit(1)
    
    print(f"\n🔎 检测敏感条款...")
    
    try:
        sensitive_detector = SensitiveTermDetector()
        sensitive_terms_map: Dict[int, Tuple[List[SensitiveTerm], List[SensitiveTerm]]] = {}
        
        for idx, result in enumerate(comparison_results):
            old_terms, new_terms = sensitive_detector.detect_in_comparison_result(result)
            sensitive_terms_map[idx] = (old_terms, new_terms)
        
        total_sensitive = sum(
            1 for old, new in sensitive_terms_map.values() 
            if old or new
        )
        print(f"   共检测到 {total_sensitive} 个含敏感条款的段落")
        
    except Exception as e:
        print(f"❌ 敏感条款检测失败: {e}")
        sys.exit(1)
    
    print(f"\n📄 生成比对报告...")
    
    try:
        html_generator = HtmlGenerator()
        report_path = os.path.join(args.output, "comparison_report.html")
        
        html_generator.generate(
            comparison_results=comparison_results,
            sensitive_terms_map=sensitive_terms_map,
            stats=stats,
            old_file_name=os.path.basename(args.old_file),
            new_file_name=os.path.basename(args.new_file),
            output_path=report_path
        )
        
        print(f"   ✓ 详细比对报告已生成: {report_path}")
        
    except Exception as e:
        print(f"❌ 报告生成失败: {e}")
        sys.exit(1)
    
    if not args.no_summary:
        print(f"\n📋 生成变更摘要...")
        
        try:
            summary_generator = SummaryGenerator()
            summaries = summary_generator.generate_summary(
                comparison_results=comparison_results,
                sensitive_terms_map=sensitive_terms_map,
                stats=stats
            )
            
            print_summary(summaries)
            
            summary_html_path = os.path.join(args.output, "change_summary.html")
            summary_generator.generate_html_summary(
                summaries=summaries,
                stats=stats,
                old_file_name=os.path.basename(args.old_file),
                new_file_name=os.path.basename(args.new_file),
                output_path=summary_html_path
            )
            print(f"   ✓ 变更摘要HTML已生成: {summary_html_path}")
            
            if not args.no_csv:
                summary_csv_path = os.path.join(args.output, "change_summary.csv")
                summary_generator.generate_csv(
                    summaries=summaries,
                    output_path=summary_csv_path
                )
                print(f"   ✓ 变更摘要CSV已生成: {summary_csv_path}")
            
        except Exception as e:
            print(f"❌ 摘要生成失败: {e}")
            sys.exit(1)
    
    print(f"\n{'='*60}")
    print("✅ 比对完成!")
    print(f"   输出目录: {os.path.abspath(args.output)}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
