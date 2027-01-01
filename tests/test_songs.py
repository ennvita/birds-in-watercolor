"""BirdNET's screen: which of its classes are sound and not species, and so count as noise.

The screen in best_for rejects a window that holds a class from not_birds() (0.12) and only
penalises other species (0.5), so a human voice filed under 'another bird' would be four times
too quiet to stop.
"""
import pytest

import songs
from songs import SOUND_CLASSES, not_birds, sound_class

# a slice of the model's en_us.txt: species, one whose common name is its scientific name, all classes
LABELS = """
Poecile atricapillus_Black-capped Chickadee
Haemorhous mexicanus_House Finch
Anhinga anhinga_Anhinga anhinga
Dog_Dog
Engine_Engine
Environmental_Environmental
Fireworks_Fireworks
Gun_Gun
Human non-vocal_Human non-vocal
Human vocal_Human vocal
Human whistle_Human whistle
Noise_Noise
Power tools_Power tools
Siren_Siren
""".strip().splitlines()


@pytest.fixture
def label_file(monkeypatch, tmp_path):
    """The model's label file, as not_birds() reads it."""
    f = tmp_path / 'en_us.txt'
    f.write_text('\n'.join(LABELS) + '\n')
    monkeypatch.setattr(songs, 'BIRDNET_LABELS', f)
    not_birds.cache_clear()
    yield f
    not_birds.cache_clear()


def test_every_class_in_the_models_list_is_noise():
    assert all(sound_class(f'{name}_{name}') for name in SOUND_CLASSES)


def test_a_class_name_that_reads_like_a_binomial_is_still_noise():
    # the gap this fixes: these four are shaped like 'Anhinga anhinga', so a shape test alone loses them
    for name in ('Human vocal', 'Human non-vocal', 'Human whistle', 'Power tools'):
        assert sound_class(f'{name}_{name}')


def test_a_species_is_not_noise():
    assert not sound_class('Poecile atricapillus_Black-capped Chickadee')
    assert not sound_class('Haemorhous mexicanus_House Finch')


def test_a_species_whose_common_name_is_its_scientific_name_stays_a_species():
    assert not sound_class('Anhinga anhinga_Anhinga anhinga')


def test_a_blank_or_half_line_is_not_noise():
    assert not sound_class('')
    assert not sound_class('Poecile atricapillus')


def test_the_eleven_classes_are_the_whole_noise_set(label_file):
    assert not_birds() == {f'{name}_{name}' for name in SOUND_CLASSES}


def test_a_human_voice_is_noise_and_not_another_bird(label_file):
    # in best_for, membership here is the difference between the 0.12 rejection and the 0.5 one
    got = not_birds()
    assert 'Human vocal_Human vocal' in got and 'Power tools_Power tools' in got
    assert not got & {'Poecile atricapillus_Black-capped Chickadee', 'Anhinga anhinga_Anhinga anhinga'}
