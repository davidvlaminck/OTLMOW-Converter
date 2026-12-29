import json
from pathlib import Path
from typing import Iterable

from otlmow_model.OtlmowModel.BaseClasses.OTLObject import OTLObject

from otlmow_converter.FileFormats.JsonLdContext import JsonLdContext


class JsonLdDecoder:
    @classmethod
    def decode_json_string(cls, json_string: str, ignore_failed_objects: bool = False, model_directory: Path = None,
                           allow_non_otl_conform_attributes: bool = True,
                           warn_for_non_otl_conform_attributes: bool = True,
                           waarde_shortcut: bool = True) -> Iterable[OTLObject]:
        dict_list = json.loads(json_string)
        context_dict = dict_list['@context'] if '@context' in dict_list else {}
        lijst = []

        for obj in dict_list['@graph']:
            try:
                rdf_dict = cls.transform_dict_to_rdf_dict(input_dict=obj, context_dict=context_dict)
                del rdf_dict['@id']
                del rdf_dict['@type']
                instance = OTLObject.from_dict(rdf_dict, model_directory=model_directory,
                                               waarde_shortcut=waarde_shortcut,
                                               cast_datetime=True, rdf=True,
                                               allow_non_otl_conform_attributes=allow_non_otl_conform_attributes,
                                               warn_for_non_otl_conform_attributes=warn_for_non_otl_conform_attributes)
                lijst.append(instance)
            except Exception as ex:
                if not ignore_failed_objects:
                    raise ex from ex
        return lijst

    @classmethod
    def transform_dict_to_rdf_dict(cls, input_dict: dict, context_dict: dict):
        new_dict = {}
        for k, v in input_dict.items():
            if ':' in k:
                k = JsonLdContext.replace_context(k, context_dict=context_dict)

            if isinstance(v, list):
                new_dict[k] = [cls._decode_value(item, context_dict) for item in v]
            else:
                new_dict[k] = cls._decode_value(v, context_dict)
        return new_dict

    @classmethod
    def _decode_value(cls, value, context_dict: dict):
        if isinstance(value, dict):
            if value.keys() == {'@value'}:
                return value['@value']
            if value.keys() == {'@id'}:
                return JsonLdContext.replace_context(value['@id'], context_dict=context_dict)
            return cls.transform_dict_to_rdf_dict(value, context_dict=context_dict)
        if isinstance(value, str) and ':' in value:
            return JsonLdContext.replace_context(value, context_dict=context_dict)
        return value
