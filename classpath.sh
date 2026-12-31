JAVA="${JAVA:-java}"
case "$(uname -s 2>/dev/null || echo Linux)" in
  MINGW*|MSYS*|CYGWIN*) SEP=";" ;;
  *) SEP=":" ;;
esac
CP=$(find .deps/META-INF -name '*.jar' |sort |paste -sd "$SEP")
FP=$(find -H .deps -maxdepth 1 -name '*.jar' ! -name server.jar ! -name ecj.jar |sort |paste -sd "$SEP")
