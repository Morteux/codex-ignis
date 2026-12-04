"""Scripted triggers of common/scripted_triggers and script values of common/script_values: the conditions and numbers the
other data sets name (is_gestalt = yes, mult = value:knights_unity_output_modifier...) (T5101):
python tools/extract/extract_scripted.py [--game DIR]"""
from pdx.output import DataSet, main
from pdx.parser import Block
from pdx.text import cond


def definitions(game, name, folder, field):
    items = [{"id": key, "file": file, field: cond(value)} for file, key, value in game.folder(folder) if isinstance(value, (Block, int, float))]
    return DataSet(name, [folder], items)


def extract(game):
    return [definitions(game, "scripted_triggers", "common/scripted_triggers", "trigger"),
            definitions(game, "script_values", "common/script_values", "value")]


if __name__ == "__main__":
    main(extract, __doc__)
