# -*- coding: utf-8 -*-
# Go 进阶课程

lessons_go_advanced = [
    {
        "id": 20,
        "name": '包管理与模块',
        "phase": '第6阶段：工程化与进阶',
        "steps": [
            {
                "concept": 'Go Modules 是官方依赖管理：\n\n  go mod init example.com/myapp\n  go get github.com/gin-gonic/gin\n  go mod tidy       // 清理依赖\n  go build ./...\n\n  go.mod 记录模块与依赖\n  go.sum 记录校验和\n\n包导入路径：\n  import (\n      "fmt"\n      "example.com/myapp/utils"\n  )\n\n导出规则：首字母大写才能被外部包使用。',
                "example": 'package main\n\nimport (\n\t"fmt"\n\t"strings"\n)\n\nfunc main() {\n\tparts := strings.Split("a,b,c", ",")\n\tfmt.Println(len(parts))\n\tfmt.Println(strings.ToUpper("go"))\n\tfmt.Println(strings.Contains("hello", "ell"))\n}',
                "exercise": {
                    "description": '用 strings 包把 "a,b,c" 分割并输出段数。',
                    "template": 'package main\n\nimport (\n\t"fmt"\n\t"strings"\n)\n\nfunc main() {\n\t\n}',
                    "sample_input": '',
                    "sample_output": '3',
                },
            },
        ],
    },
    {
        "id": 21,
        "name": '标准库常用包',
        "phase": '第6阶段：工程化与进阶',
        "steps": [
            {
                "concept": '必会标准库：\n\n  fmt       格式化输出\n  strings   字符串处理\n  strconv   类型转换\n  os        文件与环境变量\n  time      时间日期\n  sort      排序\n  math      数学\n  encoding/json  JSON 编解码\n  net/http  HTTP 服务与客户端',
                "example": 'package main\n\nimport (\n\t"encoding/json"\n\t"fmt"\n\t"sort"\n\t"strings"\n)\n\ntype User struct {\n\tName string `json:"name"`\n\tAge  int    `json:"age"`\n}\n\nfunc main() {\n\tnums := []int{5, 2, 8}\n\tsort.Ints(nums)\n\tfmt.Println(nums)\n\tb, _ := json.Marshal(User{"小明", 18})\n\tfmt.Println(string(b))\n\tvar u User\n\tjson.Unmarshal(b, &u)\n\tfmt.Println(u.Name)\n\tfmt.Println(strings.Repeat("ab", 3))\n}',
                "exercise": {
                    "description": '把结构体 User{Name: "Tom", Age: 20} 用 json.Marshal 序列化为 JSON 并输出。\n（结构体字段已带 json 标签，键名为小写 name / age）\n\n输出：{"name":"Tom","age":20}',
                    "template": 'package main\n\nimport (\n\t"encoding/json"\n\t"fmt"\n)\n\ntype User struct {\n\tName string `json:"name"`\n\tAge  int    `json:"age"`\n}\n\nfunc main() {\n\t\n}',
                    "sample_input": '',
                    "sample_output": '{"name":"Tom","age":20}',
                },
            },
        ],
    },
    {
        "id": 22,
        "name": '并发模式与sync',
        "phase": '第7阶段：并发与网络',
        "steps": [
            {
                "concept": '并发控制：\n\n  sync.Mutex        互斥锁\n  sync.RWMutex      读写锁\n  sync.WaitGroup    等待\n  sync.Once         只执行一次\n  context.Context   超时与取消\n\n  select 多路复用：\n  select {\n  case v := <-ch1: ...\n  case <-time.After(time.Second): ...\n  default: ...\n  }',
                "example": 'package main\n\nimport (\n\t"fmt"\n\t"sync"\n\t"time"\n)\n\nfunc main() {\n\tvar mu sync.Mutex\n\tcounter := 0\n\tvar wg sync.WaitGroup\n\tfor i := 0; i < 100; i++ {\n\t\twg.Add(1)\n\t\tgo func() {\n\t\t\tdefer wg.Done()\n\t\t\tmu.Lock()\n\t\t\tcounter++\n\t\t\tmu.Unlock()\n\t\t}()\n\t}\n\twg.Wait()\n\tfmt.Println(counter)\n\tch := make(chan int)\n\tselect {\n\tcase v := <-ch:\n\t\tfmt.Println(v)\n\tcase <-time.After(50 * time.Millisecond):\n\t\tfmt.Println("超时")\n\t}\n}',
                "exercise": {
                    "description": '用 sync.Mutex 保护计数器，100 个 goroutine 各加 1，输出结果。',
                    "template": 'package main\n\nimport (\n\t"fmt"\n\t"sync"\n)\n\nfunc main() {\n\tvar mu sync.Mutex\n\tcounter := 0\n\tvar wg sync.WaitGroup\n\t\n}',
                    "sample_input": '',
                    "sample_output": '100',
                },
            },
        ],
    },
    {
        "id": 23,
        "name": 'HTTP 服务',
        "phase": '第7阶段：并发与网络',
        "steps": [
            {
                "concept": '标准库 net/http 搭建服务：\n\n  http.HandleFunc("/hello", func(w http.ResponseWriter, r *http.Request) {\n      fmt.Fprintf(w, "Hello")\n  })\n  http.ListenAndServe(":8080", nil)\n\n客户端请求：\n  resp, err := http.Get(url)\n  defer resp.Body.Close()\n  body, _ := io.ReadAll(resp.Body)',
                "example": 'package main\n\nimport (\n\t"fmt"\n\t"net/http"\n)\n\nfunc hello(w http.ResponseWriter, r *http.Request) {\n\tfmt.Fprintf(w, "Hello %s", r.URL.Query().Get("name"))\n}\n\nfunc main() {\n\thttp.HandleFunc("/hello", hello)\n\thttp.ListenAndServe(":8080", nil)\n}',
                "exercise": {
                    "description": '启动 HTTP 服务，/ping 返回 "pong"。\n\n🖥 本题需要在本地终端（运行后用浏览器访问 http://localhost:8080/ping）中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": 'package main\n\nimport (\n\t"fmt"\n\t"net/http"\n)\n\nfunc main() {\n\t\n}',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 24,
        "name": '常用算法 - 排序查找',
        "phase": '第8阶段：算法与实战',
        "steps": [
            {
                "concept": 'Go 实现经典算法：\n\n  sort.Ints / sort.Slice\n  二分查找 sort.SearchInts\n  快速排序、归并排序手写实现',
                "example": 'package main\n\nimport (\n\t"fmt"\n\t"sort"\n)\n\nfunc quickSort(a []int) []int {\n\tif len(a) <= 1 {\n\t\treturn a\n\t}\n\tp := a[0]\n\tvar l, r []int\n\tfor _, v := range a[1:] {\n\t\tif v < p {\n\t\t\tl = append(l, v)\n\t\t} else {\n\t\t\tr = append(r, v)\n\t\t}\n\t}\n\tout := append(quickSort(l), p)\n\treturn append(out, quickSort(r)...)\n}\n\nfunc main() {\n\ta := []int{5, 2, 9, 1, 7}\n\tfmt.Println(quickSort(a))\n\tb := []int{1, 3, 5, 7, 9}\n\ti := sort.SearchInts(b, 7)\n\tfmt.Println(i)\n}',
                "exercise": {
                    "description": '对 [5,2,9,1,7] 快速排序并输出。',
                    "template": 'package main\n\nimport "fmt"\n\nfunc main() {\n\ta := []int{5, 2, 9, 1, 7}\n\t\n}',
                    "sample_input": '',
                    "sample_output": '[1 2 5 7 9]',
                },
            },
        ],
    },
    {
        "id": 25,
        "name": '动态规划',
        "phase": '第8阶段：算法与实战',
        "steps": [
            {
                "concept": 'DP 经典题：\n\n  斐波那契（滚动数组优化）\n  爬楼梯\n  0-1背包\n  最长递增子序列',
                "example": 'package main\n\nimport "fmt"\n\nfunc fib(n int) int {\n\tif n <= 2 {\n\t\treturn 1\n\t}\n\ta, b := 1, 1\n\tfor i := 3; i <= n; i++ {\n\t\ta, b = b, a+b\n\t}\n\treturn b\n}\n\nfunc main() {\n\tfmt.Println(fib(10))\n}',
                "exercise": {
                    "description": '用 O(1) 空间求第 10 个斐波那契数。',
                    "template": 'package main\n\nimport "fmt"\n\nfunc fib(n int) int {\n\t\n}\n\nfunc main() {\n\tfmt.Println(fib(10))\n}',
                    "sample_input": '',
                    "sample_output": '55',
                },
            },
        ],
    },
]

PHASES_GO_ADVANCED = ['第6阶段：工程化与进阶', '第7阶段：并发与网络', '第8阶段：算法与实战']
