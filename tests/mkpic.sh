# mkpic.sh NAME VIEWDIST MINSIZE WORLDFOLDER   (stops on stdin)
W=$(pwd -W); n=$1; rm -rf tests/_run/tt$n tests/_run/pic$n; cp -r testtools tests/_run/tt$n; mkdir -p tests/_run/pic$n/user; cat > tests/_run/tt$n/scripts/tour_stops.lua
sed "s/^viewing distance = .*/viewing distance = $2/;s/^object paging = true/object paging = true\nobject paging min size = $3/" profile/settings.cfg > tests/_run/pic$n/settings.cfg
sed "s#^user-data=.*#user-data=\"$W/tests/_run/pic$n/user\"#;s#^data=\"$W/testtools\"#${4:+data=\"$W/$4\"\n}data=\"$W/tests/_run/tt$n\"#" profile/openmw.cfg > tests/_run/pic$n/openmw.cfg
