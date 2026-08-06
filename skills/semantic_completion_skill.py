from typing import Dict, Optional, Any
import json
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'rules'))

from llm_rules import LLMConfiguration
from classification_rules import ClassificationRules

class SemanticCompletionSkill:
    SKILL_NAME = "LLM语义补全"
    SKILL_VERSION = "1.0.0"
    SKILL_DESCRIPTION = "基于LLM为数据库字段提供语义补全，包括业务描述、分类分级、敏感识别等"
    
    INPUT_SCHEMA = {
        "table_name": {"type": "string", "description": "表名", "required": True},
        "field_name": {"type": "string", "description": "字段名", "required": True},
        "field_type": {"type": "string", "description": "字段类型", "required": True},
        "field_comment": {"type": "string", "description": "字段描述", "required": False, "default": ""}
    }
    
    OUTPUT_SCHEMA = {
        "business_description": {"type": "string", "description": "业务含义和用途"},
        "business_owner": {"type": "string", "description": "建议的业务负责人"},
        "data_classification": {"type": "string", "description": "数据分类"},
        "sensitivity_level": {"type": "string", "description": "敏感等级(L1-L4)"},
        "retention_period": {"type": "string", "description": "数据保留周期"},
        "quality_rules": {"type": "string", "description": "数据质量规则"},
        "related_business_process": {"type": "string", "description": "关联的业务流程"}
    }
    
    FALLBACK_DEFAULTS = {
        "business_description": "待补充业务描述",
        "business_owner": "待确定",
        "data_classification": "业务信息",
        "sensitivity_level": "L2",
        "retention_period": "3年",
        "quality_rules": "无特殊规则",
        "related_business_process": "待关联"
    }

    @classmethod
    def execute(cls, input_data: Dict[str, Any]) -> Dict[str, Any]:
        table_name = input_data.get('table_name')
        field_name = input_data.get('field_name')
        field_type = input_data.get('field_type')
        field_comment = input_data.get('field_comment', '')

        result = cls.FALLBACK_DEFAULTS.copy()

        result['data_classification'] = cls._classify_by_keyword(field_name)
        result['sensitivity_level'] = ClassificationRules.classify_sensitivity(field_name)
        result['business_owner'] = ClassificationRules.suggest_business_owner(table_name) or result['business_owner']
        result['business_description'] = cls._generate_default_description(table_name, field_name, field_type)

        llm_result = cls._call_llm_with_fallback(table_name, field_name, field_type, field_comment)
        if llm_result:
            result.update(llm_result)

        return result

    @classmethod
    def _classify_by_keyword(cls, field_name: str) -> str:
        field_lower = field_name.lower()
        
        keyword_map = {
            'id': '身份标识',
            'name': '身份信息',
            'phone': '联系方式',
            'mobile': '联系方式',
            'tel': '联系方式',
            'email': '联系方式',
            'address': '地址信息',
            'amount': '财务信息',
            'money': '财务信息',
            'price': '财务信息',
            'salary': '财务信息',
            'income': '财务信息',
            'balance': '财务信息',
            'date': '时间信息',
            'time': '时间信息',
            'status': '状态信息',
            'type': '类型信息',
            'code': '编码信息'
        }
        
        for keyword, category in keyword_map.items():
            if keyword in field_lower:
                return category
        
        return '业务信息'

    @classmethod
    def _generate_default_description(cls, table_name: str, field_name: str, field_type: str) -> str:
        return f"【{table_name}】表中【{field_name}】字段，类型为【{field_type}】"

    @classmethod
    def _call_llm_with_fallback(cls, table_name: str, field_name: str, field_type: str, field_comment: str) -> Optional[Dict]:
        providers = LLMConfiguration.get_priority_providers()
        
        for provider in providers:
            if provider['name'] == 'API服务':
                result = cls._try_api_call(table_name, field_name, field_type, field_comment)
                if result:
                    return result
            elif provider['name'] == '本地模型':
                result = cls._try_local_model(table_name, field_name, field_type, field_comment)
                if result:
                    return result
            elif provider['name'] == '离线规则':
                return None
        
        return None

    @classmethod
    def _try_api_call(cls, table_name: str, field_name: str, field_type: str, field_comment: str) -> Optional[Dict]:
        try:
            prompt = LLMConfiguration.format_prompt(table_name, field_name, field_type, field_comment)
            return cls._mock_llm_response(prompt)
        except Exception:
            return None

    @classmethod
    def _try_local_model(cls, table_name: str, field_name: str, field_type: str, field_comment: str) -> Optional[Dict]:
        try:
            prompt = LLMConfiguration.format_prompt(table_name, field_name, field_type, field_comment)
            return cls._mock_llm_response(prompt)
        except Exception:
            return None

    @classmethod
    def _mock_llm_response(cls, prompt: str) -> Optional[Dict]:
        return None