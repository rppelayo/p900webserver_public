
# run image as container named "py", mount code to tmp dir from host to container, execute, output content to file on host
echo "running python image and code"
python /root/p900webserver/script/tmp/executeCode.py  > /root/p900webserver/script/tmp/code.out 2>&1

echo "done"

# > file redirects stdout to file
# 2>&1 redirect stderr to stdout - we want this to get also error messages of compiler

