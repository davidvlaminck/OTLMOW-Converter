import json
from datetime import date, datetime, time
from pathlib import Path

import pytest
from otlmow_converter.FileFormats.JsonLdDecoder import JsonLdDecoder
from otlmow_converter.FileFormats.JsonLdImporter import JsonLdImporter

model_directory_path = Path(__file__).parent.parent / 'TestModel'


@pytest.mark.parametrize(('field', 'value', 'expected'), [
    ('testStringField', {'@value': 'asset:literal'}, 'asset:literal'),
    ('testKeuzelijst', {'@id': 'choice:waarde-3'}, 'waarde-3'),
    ('testIntegerFieldMetKard', [{'@value': 0}, 2], [0, 2]),
    ('testKeuzelijstMetKard', [{'@id': 'choice:waarde-3'}, 'waarde-4'], ['waarde-3', 'waarde-4']),
])
def test_import_value_objects_and_node_references(tmp_path, field, value, expected):
    source = Path(__file__).parent / 'Testfiles' / 'unnested_attributes.jsonld'
    data = json.loads(source.read_text(encoding='utf-8'))
    data['@context']['choice'] = 'https://wegenenverkeer.data.vlaanderen.be/id/concept/KlTestKeuzelijst/'
    data['@graph'][0][f'onderdeel:AllCasesTestClass.{field}'] = value
    filepath = tmp_path / 'wrapped.jsonld'
    filepath.write_text(json.dumps(data), encoding='utf-8')

    objects = JsonLdImporter.to_objects(filepath=filepath, model_directory=model_directory_path)

    assert len(objects) == 1
    assert getattr(objects[0], field) == expected


def test_preserve_jsonld_objects_with_additional_properties():
    data = {
        'label': {'@value': 'brug', '@language': 'nl'},
        'related': {'@id': 'asset:42', 'name': {'@value': 'brug'}},
    }

    result = JsonLdDecoder.transform_dict_to_rdf_dict(data, {'asset': 'https://example.org/assets/'})

    assert result['label'] == {'@value': 'brug', '@language': 'nl'}
    assert result['related'] == {'@id': 'https://example.org/assets/42', 'name': 'brug'}


def test_import_file_unnested_attributes(recwarn):
    file_location = Path(__file__).parent / 'Testfiles' / 'unnested_attributes.jsonld'

    objects = JsonLdImporter.to_objects(filepath=file_location, model_directory=model_directory_path)
    assert len(recwarn.list) == 0

    assert len(objects) == 1

    instance = objects[0]
    assert instance.typeURI == 'https://wegenenverkeer.data.vlaanderen.be/ns/onderdeel#AllCasesTestClass'
    assert instance.assetId.identificator == '0000-0000'
    assert not instance.testBooleanField
    assert instance.testDateField == date(2019, 9, 20)
    assert instance.testDateTimeField == datetime(2001, 12, 15, 22, 22, 15)
    assert instance.testDecimalField == 79.07
    assert instance.testDecimalFieldMetKard == [10.0, 20.0]
    assert instance.testEenvoudigType.waarde == 'string1'
    assert instance.testEenvoudigTypeMetKard[0].waarde == 'string1'
    assert instance.testEenvoudigTypeMetKard[1].waarde == 'string2'
    assert instance.testIntegerField == -55
    assert instance.testIntegerFieldMetKard == [76, 2]
    assert instance.testKeuzelijst == 'waarde-4'
    assert instance.testKeuzelijstMetKard == ['waarde-4', 'waarde-3']
    assert instance.testKwantWrd.waarde == 98.21
    assert instance.testKwantWrdMetKard[0].waarde == 10.0
    assert instance.testKwantWrdMetKard[1].waarde == 20.0
    assert instance.testStringField == 'oFfeDLp'
    assert instance.testStringFieldMetKard[0] == 'string1'
    assert instance.testStringFieldMetKard[1] == 'string2'
    assert instance.testTimeField == time(11, 5, 26)


def test_import_file_nested_attributes_1_level(recwarn):
    file_location = Path(__file__).parent / 'Testfiles' / 'nested_attributes_1.jsonld'

    objects = JsonLdImporter.to_objects(filepath=file_location, model_directory=model_directory_path)
    assert len(recwarn.list) == 0

    assert len(objects) == 1

    instance = objects[0]
    assert instance.typeURI == 'https://wegenenverkeer.data.vlaanderen.be/ns/onderdeel#AllCasesTestClass'
    assert instance.assetId.identificator == '0000-0000'
    assert instance.testComplexType.testBooleanField
    assert instance.testComplexType.testKwantWrd.waarde == 65.14
    assert instance.testComplexType.testKwantWrdMetKard[0].waarde == 10.0
    assert instance.testComplexType.testKwantWrdMetKard[1].waarde == 20.0
    assert instance.testComplexType.testStringField == 'KmCtMXM'
    assert instance.testComplexType.testStringFieldMetKard[0] == 'string1'
    assert instance.testComplexType.testStringFieldMetKard[1] == 'string2'
    assert instance.testComplexTypeMetKard[0].testBooleanField
    assert not instance.testComplexTypeMetKard[1].testBooleanField
    assert instance.testComplexTypeMetKard[0].testKwantWrd.waarde == 10.0
    assert instance.testComplexTypeMetKard[1].testKwantWrd.waarde == 20.0
    assert instance.testComplexTypeMetKard[0].testKwantWrdMetKard[0].waarde is None
    assert instance.testComplexTypeMetKard[0].testKwantWrdMetKard[0].waarde is None
    assert instance.testComplexTypeMetKard[0].testStringField == 'string1'
    assert instance.testComplexTypeMetKard[1].testStringField == 'string2'
    assert instance.testUnionType.unionString == 'RWKofW'
    assert instance.testUnionType.unionKwantWrd.waarde is None
    assert instance.testUnionTypeMetKard[0].unionKwantWrd.waarde == 10.0
    assert instance.testUnionTypeMetKard[1].unionKwantWrd.waarde == 20.0


def test_import_file_nested_attributes_2_levels(recwarn):
    file_location = Path(__file__).parent / 'Testfiles' / 'nested_attributes_2.jsonld'

    objects = JsonLdImporter.to_objects(filepath=file_location, model_directory=model_directory_path)
    assert len(recwarn.list) == 0

    assert len(objects) == 1

    instance = objects[0]
    assert instance.typeURI == 'https://wegenenverkeer.data.vlaanderen.be/ns/onderdeel#AllCasesTestClass'
    assert instance.testComplexType.testComplexType2.testKwantWrd.waarde == 76.8
    assert instance.testComplexType.testComplexType2.testStringField == 'GZBzgRhOrQvfZaN'
    assert instance.testComplexType.testComplexType2MetKard[0].testKwantWrd.waarde == 10.0
    assert instance.testComplexType.testComplexType2MetKard[1].testKwantWrd.waarde == 20.0
    assert instance.testComplexType.testComplexType2MetKard[0].testStringField == 'string1'
    assert instance.testComplexType.testComplexType2MetKard[1].testStringField == 'string2'
    assert instance.testComplexTypeMetKard[0].testComplexType2.testKwantWrd.waarde == 10.0
    assert instance.testComplexTypeMetKard[1].testComplexType2.testKwantWrd.waarde == 20.0
    assert instance.testComplexTypeMetKard[0].testComplexType2.testStringField == 'string1'
    assert instance.testComplexTypeMetKard[1].testComplexType2.testStringField == 'string2'
    assert instance.testComplexTypeMetKard[0].testComplexType2MetKard[0].testKwantWrd.waarde is None
    assert instance.testComplexTypeMetKard[0].testComplexType2MetKard[0].testStringField is None

