import re
from typing import Dict, List, Tuple, Optional

class ValidationRules:
    MAX_FILE_SIZE = 10 * 1024 * 1024
    ALLOWED_EXTENSIONS = ['csv', 'json', 'xlsx']

    REQUIRED_TABLE_FIELDS = ['table_name', 'fields']
    REQUIRED_FIELD_FIELDS = ['name', 'type']

    FIELD_NAME_PATTERN = re.compile(r'^[a-zA-Z_][a-zA-Z0-9_]*$')
    TABLE_NAME_PATTERN = re.compile(r'^[a-zA-Z_][a-zA-Z0-9_]*$')

    EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    PHONE_PATTERN = re.compile(r'^1[3-9]\d{9}$')
    ID_CARD_PATTERN = re.compile(r'^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$')

    @classmethod
    def validate_file_extension(cls, filename: str) -> Tuple[bool, Optional[str]]:
        ext = filename.split('.')[-1].lower() if '.' in filename else ''
        if ext not in cls.ALLOWED_EXTENSIONS:
            return False, f"不支持的文件格式：{ext}，仅支持 {', '.join(cls.ALLOWED_EXTENSIONS)}"
        return True, None

    @classmethod
    def validate_file_size(cls, size: int) -> Tuple[bool, Optional[str]]:
        if size > cls.MAX_FILE_SIZE:
            return False, f"文件大小超过限制（最大 {cls.MAX_FILE_SIZE // 1024 // 1024}MB）"
        return True, None

    @classmethod
    def validate_table_structure(cls, data: Dict) -> List[str]:
        errors = []
        
        if not isinstance(data, dict):
            return ['数据格式必须是JSON对象']
        
        for field in cls.REQUIRED_TABLE_FIELDS:
            if field not in data:
                errors.append(f'缺少必需字段: {field}')
        
        if 'table_name' in data and not cls.TABLE_NAME_PATTERN.match(data['table_name']):
            errors.append('表名格式不正确，只能包含字母、数字和下划线')
        
        if 'fields' in data:
            if not isinstance(data['fields'], list):
                errors.append('fields 必须是数组')
            else:
                for idx, field in enumerate(data['fields']):
                    field_errors = cls._validate_field(field, idx)
                    errors.extend(field_errors)
        
        return errors

    @classmethod
    def _validate_field(cls, field: Dict, index: int) -> List[str]:
        errors = []
        
        if not isinstance(field, dict):
            return [f'第 {index + 1} 个字段必须是对象']
        
        for required in cls.REQUIRED_FIELD_FIELDS:
            if required not in field:
                errors.append(f'第 {index + 1} 个字段缺少必需属性: {required}')
        
        if 'name' in field and not cls.FIELD_NAME_PATTERN.match(field['name']):
            errors.append(f'第 {index + 1} 个字段名格式不正确: {field["name"]}')
        
        if 'type' in field and not isinstance(field['type'], str):
            errors.append(f'第 {index + 1} 个字段类型必须是字符串')
        
        if 'length' in field and not isinstance(field['length'], int):
            errors.append(f'第 {index + 1} 个字段长度必须是整数')
        
        return errors

    @classmethod
    def validate_email(cls, value: str) -> bool:
        return bool(cls.EMAIL_PATTERN.match(value))

    @classmethod
    def validate_phone(cls, value: str) -> bool:
        return bool(cls.PHONE_PATTERN.match(value))

    @classmethod
    def validate_id_card(cls, value: str) -> bool:
        return bool(cls.ID_CARD_PATTERN.match(value))