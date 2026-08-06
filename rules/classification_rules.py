from typing import Dict, List, Optional

class ClassificationRules:
    FIELD_TYPE_MAPPING = {
        'string': ['varchar', 'char', 'text', 'string', 'nvarchar', 'nchar'],
        'numeric': ['int', 'bigint', 'smallint', 'tinyint', 'decimal', 'numeric', 'float', 'double', 'number'],
        'date': ['date', 'datetime', 'timestamp', 'time', 'year'],
        'boolean': ['bool', 'boolean', 'bit'],
        'json': ['json', 'jsonb']
    }

    SENSITIVE_KEYWORDS = {
        'personal': ['id', 'name', 'phone', 'mobile', 'tel', 'email', 'address', 'birth', 'gender', 'sex'],
        'financial': ['amount', 'money', 'price', 'cost', 'salary', 'income', 'balance', 'credit', 'debit'],
        'identity': ['card', 'passport', 'license', 'cert', 'ssn', 'national_id', 'id_card', 'sfz'],
        'location': ['city', 'province', 'country', 'district', 'zip', 'postal', 'lat', 'lng', 'gps'],
        'health': ['disease', 'illness', 'diagnosis', 'medicine', 'treatment', 'hospital', 'health']
    }

    CLASSIFICATION_LEVELS = {
        'L1': {'name': '公开', 'description': '可对外公开的数据', 'color': '#10B981'},
        'L2': {'name': '内部', 'description': '仅限内部人员访问', 'color': '#3B82F6'},
        'L3': {'name': '敏感', 'description': '需要权限控制的敏感数据', 'color': '#F59E0B'},
        'L4': {'name': '机密', 'description': '高度敏感，需严格管控', 'color': '#EF4444'}
    }

    @classmethod
    def classify_sensitivity(cls, field_name: str) -> str:
        field_lower = field_name.lower()
        
        for level, keywords in cls.SENSITIVE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in field_lower:
                    return level
        
        return 'L2'

    @classmethod
    def get_classification_info(cls, level: str) -> Dict:
        return cls.CLASSIFICATION_LEVELS.get(level, cls.CLASSIFICATION_LEVELS['L2'])

    @classmethod
    def detect_field_type(cls, db_type: str) -> str:
        db_type_lower = db_type.lower()
        
        for field_type, mappings in cls.FIELD_TYPE_MAPPING.items():
            if db_type_lower in mappings:
                return field_type
        
        return 'string'

    @classmethod
    def suggest_business_owner(cls, table_name: str) -> Optional[str]:
        table_lower = table_name.lower()
        
        owner_mapping = {
            'user': '人力资源部',
            'employee': '人力资源部',
            'staff': '人力资源部',
            'customer': '客户服务部',
            'client': '客户服务部',
            'order': '销售部',
            'sales': '销售部',
            'product': '产品部',
            'inventory': '仓储部',
            'finance': '财务部',
            'payment': '财务部',
            'log': '技术部',
            'audit': '审计部'
        }
        
        for keyword, owner in owner_mapping.items():
            if keyword in table_lower:
                return owner
        
        return None