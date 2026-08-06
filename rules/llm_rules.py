from typing import Dict, Optional

class LLMConfiguration:
    API_TIMEOUT = 30
    MAX_RETRY_ATTEMPTS = 2
    RETRY_DELAY_SECONDS = 2

    LLM_PROVIDERS = {
        'api': {
            'name': 'API服务',
            'enabled': True,
            'priority': 1
        },
        'local': {
            'name': '本地模型',
            'enabled': True,
            'priority': 2
        },
        'offline': {
            'name': '离线规则',
            'enabled': True,
            'priority': 3
        }
    }

    SEMANTIC_COMPLETION_PROMPT = """
你是一位数据治理专家，请为以下数据库字段提供语义补全信息：

表名：{table_name}
字段名：{field_name}
字段类型：{field_type}
字段描述（如果有）：{field_comment}

请输出JSON格式，包含以下字段：
1. "business_description": 该字段的业务含义和用途
2. "business_owner": 建议的业务负责人（如：人力资源部、财务部等）
3. "data_classification": 数据分类（如：身份信息、财务信息、业务信息等）
4. "sensitivity_level": 敏感等级（L1-公开, L2-内部, L3-敏感, L4-机密）
5. "retention_period": 建议的数据保留周期（如：永久、7年、3年、1年、3个月）
6. "quality_rules": 数据质量规则（必填/唯一/格式验证等）
7. "related_business_process": 关联的业务流程

请确保输出是有效的JSON格式，不要包含其他文字。
"""

    @classmethod
    def get_priority_providers(cls) -> list:
        return sorted(
            [p for p in cls.LLM_PROVIDERS.values() if p['enabled']],
            key=lambda x: x['priority']
        )

    @classmethod
    def format_prompt(cls, table_name: str, field_name: str, field_type: str, field_comment: str = "") -> str:
        return cls.SEMANTIC_COMPLETION_PROMPT.format(
            table_name=table_name,
            field_name=field_name,
            field_type=field_type,
            field_comment=field_comment or "无"
        )