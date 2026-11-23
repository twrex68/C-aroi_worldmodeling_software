"""Run the second R13 case through exactly the same natural-width, grade and wall constructors."""
from mouth import output,build
import shelf
import walls


def run(out):
    grade,receiver,bed=(out/name for name in ('grade','receiver','bed'))
    for folder in (grade,receiver,bed):
        folder.mkdir()
    build(grade,body=2)
    shelf.run(receiver,grade)
    walls.run(bed,grade,receiver)


if __name__=='__main__':
    run(output())
