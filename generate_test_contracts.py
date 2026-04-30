#!/usr/bin/env python3
import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


def create_original_contract():
    doc = Document()
    
    title = doc.add_heading('软件开发服务合同', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph('合同编号：CONTRACT-2024-001')
    doc.add_paragraph('签订日期：2024年1月15日')
    doc.add_paragraph('签订地点：北京市朝阳区')
    
    doc.add_heading('第一条 合同双方', level=1)
    doc.add_paragraph('甲方（委托方）：北京科技发展有限公司')
    doc.add_paragraph('法定代表人：张三')
    doc.add_paragraph('地址：北京市海淀区中关村大街1号')
    doc.add_paragraph('联系电话：010-12345678')
    doc.add_paragraph('')
    doc.add_paragraph('乙方（受托方）：上海软件技术有限公司')
    doc.add_paragraph('法定代表人：李四')
    doc.add_paragraph('地址：上海市浦东新区张江高科技园区')
    doc.add_paragraph('联系电话：021-87654321')
    
    doc.add_heading('第二条 项目内容', level=1)
    doc.add_paragraph('甲方委托乙方开发企业管理信息系统（以下简称"本项目"），具体功能模块包括：')
    doc.add_paragraph('1. 用户管理模块：用户注册、登录、权限管理等功能')
    doc.add_paragraph('2. 数据管理模块：数据录入、查询、统计分析等功能')
    doc.add_paragraph('3. 报表生成模块：自动生成各类业务报表')
    doc.add_paragraph('4. 系统集成模块：与甲方现有ERP系统对接')
    
    doc.add_heading('第三条 合同金额及付款方式', level=1)
    doc.add_paragraph('3.1 本项目总金额为人民币 500,000元 整（大写：伍拾万元整）。')
    doc.add_paragraph('3.2 付款方式：')
    doc.add_paragraph('（1）合同签订后3个工作日内，甲方支付合同总金额的30%作为预付款，即人民币 150,000元 整。')
    doc.add_paragraph('（2）项目需求确认并完成原型设计后，甲方支付合同总金额的30%，即人民币 150,000元 整。')
    doc.add_paragraph('（3）项目完成开发并通过验收测试后，甲方支付合同总金额的30%，即人民币 150,000元 整。')
    doc.add_paragraph('（4）项目验收合格后满6个月，如无重大质量问题，甲方支付合同总金额的10%作为尾款，即人民币 50,000元 整。')
    
    doc.add_heading('第四条 项目进度', level=1)
    doc.add_paragraph('4.1 本项目开发周期为 6个月，自合同签订之日起计算。')
    doc.add_paragraph('4.2 主要里程碑：')
    doc.add_paragraph('（1）需求分析与原型设计：合同签订后1个月内完成')
    doc.add_paragraph('（2）系统设计与开发：需求确认后3个月内完成')
    doc.add_paragraph('（3）测试与验收：开发完成后1个月内完成')
    doc.add_paragraph('（4）系统上线与试运行：验收通过后1个月内完成')
    
    doc.add_heading('第五条 双方权利与义务', level=1)
    doc.add_paragraph('5.1 甲方权利与义务：')
    doc.add_paragraph('（1）甲方有权对项目进度和质量进行监督检查。')
    doc.add_paragraph('（2）甲方应及时提供项目所需的各类资料和数据。')
    doc.add_paragraph('（3）甲方应按照本合同约定及时支付款项。')
    doc.add_paragraph('（4）甲方应配合乙方进行需求确认和验收测试。')
    doc.add_paragraph('')
    doc.add_paragraph('5.2 乙方权利与义务：')
    doc.add_paragraph('（1）乙方有权按照合同约定收取款项。')
    doc.add_paragraph('（2）乙方应严格按照需求规格说明书进行开发。')
    doc.add_paragraph('（3）乙方应按时完成各阶段工作并交付成果。')
    doc.add_paragraph('（4）乙方应提供项目源代码及相关技术文档。')
    doc.add_paragraph('（5）乙方应提供1年的免费维护服务。')
    
    doc.add_heading('第六条 验收标准', level=1)
    doc.add_paragraph('6.1 乙方完成开发工作后，应向甲方提交验收申请。')
    doc.add_paragraph('6.2 甲方应在收到验收申请后10个工作日内组织验收。')
    doc.add_paragraph('6.3 验收通过标准：')
    doc.add_paragraph('（1）系统功能完全符合需求规格说明书的要求')
    doc.add_paragraph('（2）系统性能达到约定指标：响应时间不超过3秒，支持100并发用户')
    doc.add_paragraph('（3）文档完整，包括用户手册、技术文档、安装手册等')
    doc.add_paragraph('（4）通过连续7天的试运行，无重大故障')
    
    doc.add_heading('第七条 违约责任', level=1)
    doc.add_paragraph('7.1 如甲方未按约定时间支付款项，每逾期一日，应按逾期金额的 0.1‰ 向乙方支付违约金。')
    doc.add_paragraph('7.2 如乙方未按约定时间交付项目成果，每逾期一日，应按合同总金额的 0.1‰ 向甲方支付违约金。')
    doc.add_paragraph('7.3 如逾期超过30日，守约方有权解除本合同，并要求违约方承担合同总金额 10% 的违约金。')
    doc.add_paragraph('7.4 如因一方违约给对方造成损失的，违约方还应赔偿对方因此遭受的全部损失。')
    
    doc.add_heading('第八条 保密条款', level=1)
    doc.add_paragraph('8.1 双方应对在合同履行过程中知悉的对方商业秘密、技术信息等予以保密。')
    doc.add_paragraph('8.2 未经对方书面同意，任何一方不得向第三方泄露保密信息。')
    doc.add_paragraph('8.3 本保密义务在合同终止后 3年 内继续有效。')
    
    doc.add_heading('第九条 知识产权', level=1)
    doc.add_paragraph('9.1 本项目开发完成后的软件著作权归甲方所有。')
    doc.add_paragraph('9.2 乙方享有在其宣传材料中注明本项目案例的权利。')
    doc.add_paragraph('9.3 乙方不得将本项目的技术方案用于其他类似项目。')
    
    doc.add_heading('第十条 争议解决', level=1)
    doc.add_paragraph('10.1 因本合同引起的或与本合同有关的任何争议，双方应首先通过友好协商解决。')
    doc.add_paragraph('10.2 如协商不成，任何一方均可向 北京市朝阳区 人民法院提起诉讼。')
    
    doc.add_heading('第十一条 其他', level=1)
    doc.add_paragraph('11.1 本合同自双方签字盖章之日起生效。')
    doc.add_paragraph('11.2 本合同未尽事宜，双方可另行签订补充协议。')
    doc.add_paragraph('11.3 本合同一式四份，甲乙双方各执两份，具有同等法律效力。')
    
    doc.add_paragraph('')
    doc.add_paragraph('')
    doc.add_paragraph('甲方（盖章）：____________________')
    doc.add_paragraph('法定代表人或授权代表（签字）：__________')
    doc.add_paragraph('日期：__________')
    doc.add_paragraph('')
    doc.add_paragraph('乙方（盖章）：____________________')
    doc.add_paragraph('法定代表人或授权代表（签字）：__________')
    doc.add_paragraph('日期：__________')
    
    output_dir = os.path.join(os.path.dirname(__file__), 'test_data')
    os.makedirs(output_dir, exist_ok=True)
    
    file_path = os.path.join(output_dir, 'contract_original.docx')
    doc.save(file_path)
    print(f"✓ 原始合同已生成: {file_path}")
    return file_path


def create_revised_contract():
    doc = Document()
    
    title = doc.add_heading('软件开发服务合同', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph('合同编号：CONTRACT-2024-001')
    doc.add_paragraph('签订日期：2024年1月15日')
    doc.add_paragraph('签订地点：北京市朝阳区')
    
    doc.add_heading('第一条 合同双方', level=1)
    doc.add_paragraph('甲方（委托方）：北京科技发展有限公司')
    doc.add_paragraph('法定代表人：张三')
    doc.add_paragraph('地址：北京市海淀区中关村大街1号')
    doc.add_paragraph('联系电话：010-12345678')
    doc.add_paragraph('')
    doc.add_paragraph('乙方（受托方）：上海软件技术有限公司')
    doc.add_paragraph('法定代表人：李四')
    doc.add_paragraph('地址：上海市浦东新区张江高科技园区')
    doc.add_paragraph('联系电话：021-87654321')
    
    doc.add_heading('第二条 项目内容', level=1)
    doc.add_paragraph('甲方委托乙方开发企业管理信息系统（以下简称"本项目"），具体功能模块包括：')
    doc.add_paragraph('1. 用户管理模块：用户注册、登录、权限管理等功能')
    doc.add_paragraph('2. 数据管理模块：数据录入、查询、统计分析等功能')
    doc.add_paragraph('3. 报表生成模块：自动生成各类业务报表')
    
    doc.add_heading('第三条 合同金额及付款方式', level=1)
    doc.add_paragraph('3.1 本项目总金额为人民币 450,000元 整（大写：肆拾伍万元整）。')
    doc.add_paragraph('3.2 付款方式：')
    doc.add_paragraph('（1）合同签订后3个工作日内，甲方支付合同总金额的30%作为预付款，即人民币 135,000元 整。')
    doc.add_paragraph('（2）项目需求确认并完成原型设计后，甲方支付合同总金额的30%，即人民币 135,000元 整。')
    doc.add_paragraph('（3）项目完成开发并通过验收测试后，甲方支付合同总金额的30%，即人民币 135,000元 整。')
    doc.add_paragraph('（4）项目验收合格后满12个月，如无重大质量问题，甲方支付合同总金额的10%作为尾款，即人民币 45,000元 整。')
    
    doc.add_heading('第四条 项目进度', level=1)
    doc.add_paragraph('4.1 本项目开发周期为 8个月，自合同签订之日起计算。')
    doc.add_paragraph('4.2 主要里程碑：')
    doc.add_paragraph('（1）需求分析与原型设计：合同签订后1个月内完成')
    doc.add_paragraph('（2）系统设计与开发：需求确认后5个月内完成')
    doc.add_paragraph('（3）测试与验收：开发完成后1个月内完成')
    doc.add_paragraph('（4）系统上线与试运行：验收通过后1个月内完成')
    
    doc.add_heading('第五条 双方权利与义务', level=1)
    doc.add_paragraph('5.1 甲方权利与义务：')
    doc.add_paragraph('（1）甲方有权对项目进度和质量进行监督检查。')
    doc.add_paragraph('（2）甲方应及时提供项目所需的各类资料和数据。')
    doc.add_paragraph('（3）甲方应按照本合同约定及时支付款项。')
    doc.add_paragraph('（4）甲方应配合乙方进行需求确认和验收测试。')
    doc.add_paragraph('')
    doc.add_paragraph('5.2 乙方权利与义务：')
    doc.add_paragraph('（1）乙方有权按照合同约定收取款项。')
    doc.add_paragraph('（2）乙方应严格按照需求规格说明书进行开发。')
    doc.add_paragraph('（3）乙方应按时完成各阶段工作并交付成果。')
    doc.add_paragraph('（4）乙方应提供项目源代码及相关技术文档。')
    doc.add_paragraph('（5）乙方应提供6个月的免费维护服务。')
    
    doc.add_heading('第六条 验收标准', level=1)
    doc.add_paragraph('6.1 乙方完成开发工作后，应向甲方提交验收申请。')
    doc.add_paragraph('6.2 甲方应在收到验收申请后15个工作日内组织验收。')
    doc.add_paragraph('6.3 验收通过标准：')
    doc.add_paragraph('（1）系统功能完全符合需求规格说明书的要求')
    doc.add_paragraph('（2）系统性能达到约定指标：响应时间不超过5秒，支持50并发用户')
    doc.add_paragraph('（3）文档完整，包括用户手册、技术文档、安装手册等')
    doc.add_paragraph('（4）通过连续7天的试运行，无重大故障')
    
    doc.add_heading('第七条 违约责任', level=1)
    doc.add_paragraph('7.1 如甲方未按约定时间支付款项，每逾期一日，应按逾期金额的 0.05‰ 向乙方支付违约金。')
    doc.add_paragraph('7.2 如乙方未按约定时间交付项目成果，每逾期一日，应按合同总金额的 0.05‰ 向甲方支付违约金。')
    doc.add_paragraph('7.3 如逾期超过45日，守约方有权解除本合同，并要求违约方承担合同总金额 5% 的违约金。')
    doc.add_paragraph('7.4 如因一方违约给对方造成损失的，违约方还应赔偿对方因此遭受的全部损失。')
    
    doc.add_heading('第八条 保密条款', level=1)
    doc.add_paragraph('8.1 双方应对在合同履行过程中知悉的对方商业秘密、技术信息等予以保密。')
    doc.add_paragraph('8.2 未经对方书面同意，任何一方不得向第三方泄露保密信息。')
    doc.add_paragraph('8.3 本保密义务在合同终止后 1年 内继续有效。')
    
    doc.add_heading('第九条 知识产权', level=1)
    doc.add_paragraph('9.1 本项目开发完成后的软件著作权归双方共同所有。')
    doc.add_paragraph('9.2 乙方享有在其宣传材料中注明本项目案例的权利。')
    doc.add_paragraph('9.3 乙方不得将本项目的技术方案用于其他类似项目。')
    
    doc.add_heading('第十条 争议解决', level=1)
    doc.add_paragraph('10.1 因本合同引起的或与本合同有关的任何争议，双方应首先通过友好协商解决。')
    doc.add_paragraph('10.2 如协商不成，任何一方均可向 上海仲裁委员会 申请仲裁。')
    
    doc.add_heading('第十一条 其他', level=1)
    doc.add_paragraph('11.1 本合同自双方签字盖章之日起生效。')
    doc.add_paragraph('11.2 本合同未尽事宜，双方可另行签订补充协议。')
    doc.add_paragraph('11.3 本合同一式四份，甲乙双方各执两份，具有同等法律效力。')
    
    doc.add_paragraph('')
    doc.add_paragraph('')
    doc.add_paragraph('甲方（盖章）：____________________')
    doc.add_paragraph('法定代表人或授权代表（签字）：__________')
    doc.add_paragraph('日期：__________')
    doc.add_paragraph('')
    doc.add_paragraph('乙方（盖章）：____________________')
    doc.add_paragraph('法定代表人或授权代表（签字）：__________')
    doc.add_paragraph('日期：__________')
    
    output_dir = os.path.join(os.path.dirname(__file__), 'test_data')
    os.makedirs(output_dir, exist_ok=True)
    
    file_path = os.path.join(output_dir, 'contract_revised.docx')
    doc.save(file_path)
    print(f"✓ 修订版合同已生成: {file_path}")
    return file_path


def list_changes():
    print("\n" + "="*60)
    print("📋 修订版合同中的10处隐蔽修改清单：")
    print("="*60)
    
    changes = [
        {
            "编号": 1,
            "类型": "删除",
            "位置": "第二条 项目内容",
            "原始": "4. 系统集成模块：与甲方现有ERP系统对接",
            "修订": "（已删除该条款）",
            "敏感类别": "权利义务/项目内容"
        },
        {
            "编号": 2,
            "类型": "金额修改",
            "位置": "第三条 合同金额",
            "原始": "总金额 500,000元",
            "修订": "总金额 450,000元",
            "敏感类别": "金额"
        },
        {
            "编号": 3,
            "类型": "期限修改",
            "位置": "第三条 付款方式-尾款",
            "原始": "验收合格后满6个月支付尾款",
            "修订": "验收合格后满12个月支付尾款",
            "敏感类别": "期限/付款方式"
        },
        {
            "编号": 4,
            "类型": "期限修改",
            "位置": "第四条 项目进度",
            "原始": "开发周期 6个月",
            "修订": "开发周期 8个月",
            "敏感类别": "期限"
        },
        {
            "编号": 5,
            "类型": "期限修改",
            "位置": "第五条 维护服务",
            "原始": "1年免费维护服务",
            "修订": "6个月免费维护服务",
            "敏感类别": "期限/权利义务"
        },
        {
            "编号": 6,
            "类型": "期限修改",
            "位置": "第六条 验收时间",
            "原始": "收到验收申请后10个工作日内验收",
            "修订": "收到验收申请后15个工作日内验收",
            "敏感类别": "期限"
        },
        {
            "编号": 7,
            "类型": "性能指标修改",
            "位置": "第六条 验收标准-性能",
            "原始": "响应时间不超过3秒，支持100并发用户",
            "修订": "响应时间不超过5秒，支持50并发用户",
            "敏感类别": "验收标准"
        },
        {
            "编号": 8,
            "类型": "违约责任修改",
            "位置": "第七条 违约金比例",
            "原始": "每日违约金 0.1‰",
            "修订": "每日违约金 0.05‰",
            "敏感类别": "违约责任"
        },
        {
            "编号": 9,
            "类型": "违约责任修改",
            "位置": "第七条 解除条件",
            "原始": "逾期超过30日可解除，违约金10%",
            "修订": "逾期超过45日可解除，违约金5%",
            "敏感类别": "违约责任"
        },
        {
            "编号": 10,
            "类型": "争议解决修改",
            "位置": "第十条 争议解决方式",
            "原始": "向北京市朝阳区人民法院提起诉讼",
            "修订": "向上海仲裁委员会申请仲裁",
            "敏感类别": "争议解决"
        },
    ]
    
    for change in changes:
        print(f"\n【修改 {change['编号']}】{change['敏感类别']}")
        print(f"   类型: {change['类型']}")
        print(f"   位置: {change['位置']}")
        print(f"   原始: {change['原始']}")
        print(f"   修订: {change['修订']}")
    
    print("\n" + "="*60)
    print("以上修改涵盖：")
    print("  - 金额修改：1处（合同总金额）")
    print("  - 期限修改：5处（付款期限、开发周期、维护期限、验收期限、保密期限）")
    print("  - 违约责任修改：2处（违约金比例、解除条件）")
    print("  - 条款删除：1处（系统集成模块）")
    print("  - 争议解决修改：1处（诉讼变仲裁）")
    print("  - 性能指标修改：1处（响应时间和并发数）")
    print("="*60 + "\n")


if __name__ == "__main__":
    print("="*60)
    print("📄 生成测试合同文档")
    print("="*60)
    
    original = create_original_contract()
    revised = create_revised_contract()
    
    list_changes()
