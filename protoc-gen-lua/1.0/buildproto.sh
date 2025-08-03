
cd "/home/lua/"

for file in `ls`
do
	if [ -f $file ]; then
		extension="${file##*.}"
		if [ "proto" = $extension ]; then
			echo building $file
			`protoc --plugin=protoc-gen-lua="/opt/protoc-gen-lua/plugin/protoc-gen-lua" --lua_out=/home/lua/ $file`
		fi
	fi
done
echo done
