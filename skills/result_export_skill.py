from typing import Dict, List, Any, Optional
import json
import csv
from io import StringIO

class ResultExportSkill:
    SKILL_NAME = "结果导出"
    SKILL_VERSION = "1.0.0"
    SKILL_DESCRIPTION = "将处理后的表结构数据导出为Excel/JSON/Markdown格式"
    
    INPUT_SCHEMA = {
        "table_name": {"type": "string", "description": "表名", "required": True},
        "fields": {"type": "list", "description": "字段列表", "required": True},
        "export_format": {"type": "string", "description": "导出格式(excel/json/markdown)", "required": True}
    }
    
    OUTPUT_SCHEMA = {
        "content": {"type": "string", "description": "导出内容"},
        "file_name": {"type": "string", "description": "建议的文件名"},
        "mime_type": {"type": "string", "description": "MIME类型"}
    }

    MIME_TYPES = {
        "json": "application/json",
        "csv": "text/csv",
        "markdown": "text/markdown"
    }

    @classmethod
    def execute(cls, input_data: Dict[str, Any]) -> Dict[str, Any]:
        table_name = input_data.get('table_name', 'table')
        fields = input_data.get('fields', [])
        export_format = input_data.get('export_format', 'json').lower()

        file_name = f"{table_name}_{cls._get_timestamp()}.{export_format}"

        if export_format == 'json':
            content = cls._export_to_json(fields)
        elif export_format == 'csv':
            content = cls._export_to_csv(table_name, fields)
        elif export_format == 'markdown':
            content = cls._export_to_markdown(table_name, fields)
        else:
            return {"error": f"不支持的导出格式: {export_format}"}

        return {
            "content": content,
            "file_name": file_name,
            "mime_type": cls.MIME_TYPES.get(export_format, "text/plain")
        }

    @classmethod
    def _export_to_json(cls, fields: List[Dict]) -> str:
        result = {
            "table_name": fields[0].get('table_name', 'unknown') if fields else 'unknown',
            "fields": fields,
            "export_time": cls._get_timestamp()
        }
        return json.dumps(result, ensure_ascii=False, indent=2)

    @classmethod
    def _export_to_csv(cls, table_name: str, fields: List[Dict]) -> str:
        output = StringIO()
        writer = csv.writer(output)

        headers = ['字段名', '类型', '业务描述', '数据分类', '敏感等级', '业务负责人', '保留周期', '质量规则']
        writer.writerow(headers)

        for field in fields:
            row = [
                field.get('name', ''),
                field.get('type', ''),
                field.get('business_description', ''),
                field.get('data_classification', ''),
                field.get('sensitivity_level', ''),
                field.get('business_owner', ''),
                field.get('retention_period', ''),
                field.get('quality_rules', '')
            ]
            writer.writerow(row)

        return output.getvalue()

    @classmethod
    def _export_to_markdown(cls, table_name: str, fields: List[Dict]) -> str:
        lines = []
        lines.append(f"# {table_name} 表结构")
        lines.append("")
        lines.append("## 表信息")
        lines.append("")
        lines.append(f"- 表名: {table_name}")
        lines.append(f"- 字段数: {len(fields)}")
        lines.append(f"- 导出时间: {cls._get_timestamp()}")
        lines.append("")
        lines.append("## 字段详情")
        lines.append("")
        lines.append("| 字段名 | 类型 | 业务描述 | 数据分类 | 敏感等级 | 业务负责人 | 保留周期 | 质量规则 |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")

        for field in fields:
            lines.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
                field.get('name', ''),
                field.get('type', ''),
                field.get('business_description', ''),
                field.get('data_classification', ''),
                field.get('sensitivity_level', ''),
                field.get('business_owner', ''),
                field.get('retention_period', ''),
                field.get('quality_rules', '')
            ))

        return "\n".join(lines)

    @classmethod
    def _get_timestamp(cls) -> str:
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")