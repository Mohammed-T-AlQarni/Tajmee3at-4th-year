#!/bin/bash
# add_slides.sh <tajme3at-slide-text.zip>  -> puts the private slide text in the work folder (never copy it into the public repo)
set -e; cd /home/claude/work; python3 -I -c "
import zipfile,sys
z=zipfile.ZipFile(sys.argv[1])
for n in z.namelist():
    assert n.startswith(('explain/in/','explain/slides.pkl','ailec/src/')) and '..' not in n, n
z.extractall('/home/claude/work')" "$1"; echo "slide text ready"; ls ailec/src | wc -l
