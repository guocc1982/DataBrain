from typing import Dict, List, Any, Optional
import csv
import json

class TableParserSkill:
    SKILL_NAME = "表结构解析"
    SKILL_VERSION = "1.0.0"
    SKILL_DESCRIPTION = "解析CSV/JSON文件，提取表结构信息"
    
    INPUT_SCHEMA = {
        "file_content": {"type": "string", "description": "文件内容", "required": True},
        "file_type": {"type": "string", "description": "文件类型(csv/json)", "required": True}
    }
    
    OUTPUT_SCHEMA = {
        "table_name": {"type": "string", "description": "表名"},
        "fields": {"type": "list", "description": "字段列表", "items": {
            "name": {"type": "string", "description": "字段名"},
            "type": {"type": "string", "description": "字段类型"},
            "comment": {"type": "string", "description": "字段注释"}
        }},
        "row_count": {"type": "integer", "description": "数据行数"}
    }

    @classmethod
    def execute(cls, input_data: Dict[str, Any]) -> Dict[str, Any]:
        file_content = input_data.get('file_content', '')
        file_type = input_data.get('file_type', '').lower()

        if file_type == 'csv':
            return cls._parse_csv(file_content)
        elif file_type == 'json':
            return cls._parse_json(file_content)
        else:
            return {"error": f"不支持的文件类型: {file_type}"}

    @classmethod
    def _parse_csv(cls, content: str) -> Dict[str, Any]:
        lines = content.strip().split('\n')
        if not lines:
            return {"error": "CSV内容为空"}

        dialect = cls._detect_csv_dialect(content)
        
        try:
            reader = csv.reader(lines, delimiter=dialect['delimiter'])
            rows = list(reader)
            
            if len(rows) < 1:
                return {"error": "CSV无表头"}
            
            headers = rows[0]
            data_rows = rows[1:]
            
            fields = []
            for header in headers:
                clean_name = cls._clean_field_name(header)
                inferred_type = cls._infer_type_from_rows(data_rows, headers.index(header))
                
                fields.append({
                    "name": clean_name,
                    "type": inferred_type,
                    "comment": ""
                })
            
            return {
                "table_name": "imported_table",
                "fields": fields,
                "row_count": len(data_rows)
            }
        
        except Exception as e:
            return {"error": f"CSV解析错误: {str(e)}"}

    @classmethod
    def _parse_json(cls, content: str) -> Dict[str, Any]:
        try:
            data = json.loads(content)
            
            if isinstance(data, dict) and 'fields' in data:
                return {
                    "table_name": data.get('table_name', 'imported_table'),
                    "fields": data.get('fields', []),
                    "row_count": 0
                }
            elif isinstance(data, list) and len(data) > 0:
                first_row = data[0]
                if isinstance(first_row, dict):
                    fields = []
                    for key in first_row.keys():
                        clean_name = cls._clean_field_name(key)
                        inferred_type = cls._infer_type_from_value(first_row[key])
                        fields.append({
                            "name": clean_name,
                            "type": inferred_type,
                            "comment": ""
                        })
                    return {
                        "table_name": "imported_table",
                        "fields": fields,
                        "row_count": len(data)
                    }
            
            return {"error": "JSON格式不支持"}
        
        except json.JSONDecodeError as e:
            return {"error": f"JSON解析错误: {str(e)}"}

    @classmethod
    def _detect_csv_dialect(cls, content: str) -> Dict:
        comma_count = content.count(',')
        semicolon_count = content.count(';')
        tab_count = content.count('\t')
        
        if comma_count >= semicolon_count and comma_count >= tab_count:
            return {'delimiter': ','}
        elif semicolon_count >= comma_count and semicolon_count >= tab_count:
            return {'delimiter': ';'}
        else:
            return {'delimiter': '\t'}

    @classmethod
    def _clean_field_name(cls, name: str) -> str:
        name = name.strip()
        name = name.replace(' ', '_').replace('-', '_').replace('.', '_')
        name = ''.join(c for c in name if c.isalnum() or c == '_')
        if name and name[0].isdigit():
            name = '_' + name
        return name.lower()

    @classmethod
    def _infer_type_from_rows(cls, rows: List[List[str]], column_index: int) -> str:
        for row in rows:
            if column_index < len(row):
                value = row[column_index].strip()
                if value:
                    return cls._infer_type_from_value(value)
        return 'string'

    @classmethod
    def _infer_type_from_value(cls, value: Any) -> str:
        if value is None:
            return 'string'
        
        str_value = str(value).strip()
        
        if str_value.lower() in ['true', 'false', 'yes', 'no']:
            return 'boolean'
        
        if cls._is_numeric(str_value):
            return 'numeric'
        
        if cls._is_date(str_value):
            return 'date'
        
        return 'string'

    @classmethod
    def _is_numeric(cls, value: str) -> bool:
        try:
            float(value)
            return True
        except ValueError:
            return False

    @classmethod
    def _is_date(cls, value: str) -> bool:
        date_patterns = [
            r'^\d{4}-\d{2}-\d{2}$',
            r'^\d{4}/\d{2}/\d{2}$',
            r'^\d{2}/\d{2}/\d{4}$',
            r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$',
            r'^\d{2}-\d{2}-\d{4}$'
        ]
        
        import re
        for pattern in date_patterns:
            if re.match(pattern, value):
                return True
        return False