import pytest

from healthcare_pipeline.cli import LAYERS, load_config, schema_plan


def test_empty_plan():
    assert len(schema_plan(set())) == 6
    assert all(x['action'] == 'create' for x in schema_plan(set()))


def test_repeat_plan():
    assert all(x['action'] == 'keep' for x in schema_plan(set(LAYERS)))


def test_partial_plan():
    assert schema_plan({'bronze'})[0]['action'] == 'keep'


@pytest.mark.parametrize('catalog', ['healthcare_prod', 'bad;drop', ''])
def test_invalid_catalog(tmp_path, catalog):
    p = tmp_path / 'config.yaml'
    p.write_text(f'environment: dev\nprofile: DEV\ncluster_id: test\ncatalog: "{catalog}"\n')
    with pytest.raises(ValueError):
        load_config(p)
