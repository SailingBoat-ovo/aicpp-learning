# -*- coding: utf-8 -*-
# Go 基础课程

lessons_go = [
    {
        "id": 0,
        "name": '第一个Go程序',
        "phase": '第1阶段：Go基础入门',
        "steps": [
            {
                "concept": 'Go 程序以 package 组织，入口是 main 包中的 main 函数。\n\n  package main\n\n  import "fmt"\n\n  func main() {\n      fmt.Println("Hello, World!")\n  }\n\n运行：go run main.go\n编译：go build -o app main.go\n\n注意：Go 的大小写决定可见性，大写开头为导出（public）。',
                "example": 'package main\n\nimport "fmt"\n\nfunc main() {\n\tfmt.Println("Hello, World!")\n}',
                "exercise": {
                    "description": '输出 Hello, World!',
                    "template": 'package main\n\nimport "fmt"\n\nfunc main() {\n\t\n}',
                    "sample_input": '',
                    "sample_output": 'Hello, World!',
                },
            },
            {
                "concept": 'fmt 常用输出：\n\n  fmt.Println(...)     输出并换行，自动加空格\n  fmt.Print(...)       不换行\n  fmt.Printf("%d %s\\n", x, s)   格式化\n\n  格式动词：%d 整数  %s 字符串  %f 浮点  %v 通用  %T 类型',
                "example": 'package main\n\nimport "fmt"\n\nfunc main() {\n\tname := "小明"\n\tage := 18\n\tfmt.Printf("%s 今年 %d 岁\\n", name, age)\n\tfmt.Println("值:", age, "类型:", "int")\n\tfmt.Printf("类型是 %T\\n", age)\n}',
                "exercise": {
                    "description": '用 Printf 输出 "年龄: 18"。',
                    "template": 'package main\n\nimport "fmt"\n\nfunc main() {\n\tage := 18\n\t\n}',
                    "sample_input": '',
                    "sample_output": '年龄: 18',
                },
            },
        ],
    },
    {
        "id": 1,
        "name": '变量与数据类型',
        "phase": '第1阶段：Go基础入门',
        "steps": [
            {
                "concept": 'Go 变量声明：\n\n  var a int = 1\n  var b = 2            // 类型推断\n  c := 3               // 短声明（只能在函数内）\n  var x, y int = 1, 2\n  var (            // 分组声明\n      name string = "a"\n      age  int    = 1\n  )\n\n常量：const Pi = 3.14\n\n基本类型：int int8/16/32/64、uint、float32/64、string、bool、byte、rune',
                "example": 'package main\n\nimport "fmt"\n\nfunc main() {\n\tvar a int = 1\n\tb := 2\n\tvar c float64 = 3.14\n\tvar s string = "Go"\n\tvar ok bool = true\n\tconst Pi = 3.14159\n\tfmt.Println(a, b, c, s, ok)\n\tfmt.Println(Pi)\n}',
                "exercise": {
                    "description": '声明 int 变量 score 为 100 并输出。',
                    "template": 'package main\n\nimport "fmt"\n\nfunc main() {\n\t\n}',
                    "sample_input": '',
                    "sample_output": '100',
                },
            },
            {
                "concept": '零值机制：Go 变量声明后自动初始化。\n\n  数值 -> 0\n  字符串 -> ""\n  布尔 -> false\n  指针/slice/map/接口 -> nil\n\n类型转换必须显式：\n  int(3.14)  => 3\n  float64(1) => 1.0\n  string(65) => "A"（rune 转字符串）\n  strconv.Itoa(65) => "65"',
                "example": 'package main\n\nimport (\n\t"fmt"\n\t"strconv"\n)\n\nfunc main() {\n\tvar n int\n\tvar s string\n\tfmt.Printf("%d|%q\\n", n, s)\n\tf := 3.99\n\tfmt.Println(int(f))\n\tfmt.Println(strconv.Itoa(42) + "!")\n}',
                "exercise": {
                    "description": '把 float64 变量 3.99 转换为 int 并输出。',
                    "template": 'package main\n\nimport "fmt"\n\nfunc main() {\n\tf := 3.99\n\t\n}',
                    "sample_input": '',
                    "sample_output": '3',
                },
            },
        ],
    },
    {
        "id": 2,
        "name": '流程控制',
        "phase": '第2阶段：控制流程',
        "steps": [
            {
                "concept": '条件：\n\n  if x > 0 {\n  } else if x < 0 {\n  } else {\n  }\n\n  注意：条件不加括号；左大括号不能换行。\n\n  if v := f(); v > 0 { }   // 可带初始化语句\n\nswitch（默认自动 break）：\n  switch x {\n  case 1: ...\n  case 2, 3: ...\n  default: ...\n  }\n\n  无条件的 switch 可当 if-else 链使用。',
                "example": 'package main\n\nimport "fmt"\n\nfunc main() {\n\tscore := 85\n\tif score >= 90 {\n\t\tfmt.Println("优秀")\n\t} else if score >= 60 {\n\t\tfmt.Println("及格")\n\t} else {\n\t\tfmt.Println("不及格")\n\t}\n\tday := 3\n\tswitch day {\n\tcase 1:\n\t\tfmt.Println("周一")\n\tcase 3:\n\t\tfmt.Println("周三")\n\tdefault:\n\t\tfmt.Println("其他")\n\t}\n}',
                "exercise": {
                    "description": '判断 85 分：>=90 优秀，>=60 及格，否则不及格。',
                    "template": 'package main\n\nimport "fmt"\n\nfunc main() {\n\tscore := 85\n\t\n}',
                    "sample_input": '',
                    "sample_output": '及格',
                },
            },
            {
                "concept": '循环：Go 只有 for 一种循环。\n\n  for i := 0; i < 5; i++ { }\n  for cond { }              // 相当于 while\n  for { }                   // 无限循环\n\n  // range 遍历\n  for i, v := range arr { }\n  for k, v := range m { }\n  for _, v := range arr { }   // 忽略下标\n\n  break / continue / goto',
                "example": 'package main\n\nimport "fmt"\n\nfunc main() {\n\tfor i := 1; i <= 5; i++ {\n\t\tfmt.Print(i, " ")\n\t}\n\tfmt.Println()\n\tarr := []int{3, 1, 4}\n\tfor _, v := range arr {\n\t\tfmt.Print(v, " ")\n\t}\n\tfmt.Println()\n\tsum := 0\n\tfor i := 1; i <= 100; i++ {\n\t\tsum += i\n\t}\n\tfmt.Println(sum)\n}',
                "exercise": {
                    "description": '用 for 循环输出 1 到 5（空格分隔）。',
                    "template": 'package main\n\nimport "fmt"\n\nfunc main() {\n\t\n}',
                    "sample_input": '',
                    "sample_output": '1 2 3 4 5',
                },
            },
        ],
    },
    {
        "id": 3,
        "name": '函数与多返回值',
        "phase": '第3阶段：函数与复合类型',
        "steps": [
            {
                "concept": 'Go 函数：\n\n  func add(a, b int) int {\n      return a + b\n  }\n\n多返回值（Go 特色）：\n  func div(a, b int) (int, error) {\n      if b == 0 {\n          return 0, errors.New("除零")\n      }\n      return a / b, nil\n  }\n  v, err := div(10, 2)\n\n命名返回值、可变参数 func sum(nums ...int) int',
                "example": 'package main\n\nimport (\n\t"errors"\n\t"fmt"\n)\n\nfunc div(a, b int) (int, error) {\n\tif b == 0 {\n\t\treturn 0, errors.New("除数不能为0")\n\t}\n\treturn a / b, nil\n}\n\nfunc sum(nums ...int) int {\n\ttotal := 0\n\tfor _, n := range nums {\n\t\ttotal += n\n\t}\n\treturn total\n}\n\nfunc main() {\n\tv, err := div(10, 2)\n\tfmt.Println(v, err)\n\t_, err2 := div(1, 0)\n\tfmt.Println(err2)\n\tfmt.Println(sum(1, 2, 3, 4))\n}',
                "exercise": {
                    "description": '编写函数 div(a, b int) (int, error)，b 为 0 时返回错误。',
                    "template": 'package main\n\nimport (\n\t"errors"\n\t"fmt"\n)\n\nfunc div(a, b int) (int, error) {\n\t\n}\n\nfunc main() {\n\tv, err := div(10, 2)\n\tfmt.Println(v, err)\n}',
                    "sample_input": '',
                    "sample_output": '5 <nil>',
                },
            },
        ],
    },
    {
        "id": 4,
        "name": '数组、切片与map',
        "phase": '第3阶段：函数与复合类型',
        "steps": [
            {
                "concept": '数组（定长）与切片（变长）：\n\n  var a [3]int = [3]int{1, 2, 3}   // 数组\n  s := []int{1, 2, 3}              // 切片\n  s = append(s, 4)                 // 追加\n  s[0:2]                           // 截取 [0,2)\n  len(s) / cap(s)\n  make([]int, 3, 5)                // 长度3容量5\n\nmap（哈希表）：\n  m := make(map[string]int)\n  m["a"] = 1\n  v, ok := m["a"]    // 判断存在\n  delete(m, "a")',
                "example": 'package main\n\nimport (\n\t"fmt"\n\t"sort"\n)\n\nfunc main() {\n\ts := []int{5, 2, 8}\n\ts = append(s, 1)\n\tsort.Ints(s)\n\tfmt.Println(s)\n\tfmt.Println(len(s))\n\tm := map[string]int{"a": 1}\n\tm["b"] = 2\n\tif v, ok := m["a"]; ok {\n\t\tfmt.Println("a =", v)\n\t}\n}',
                "exercise": {
                    "description": '定义切片 [3,1,4]，追加 5 并输出。',
                    "template": 'package main\n\nimport "fmt"\n\nfunc main() {\n\ts := []int{3, 1, 4}\n\t\n}',
                    "sample_input": '',
                    "sample_output": '[3 1 4 5]',
                },
            },
        ],
    },
    {
        "id": 5,
        "name": '结构体与方法',
        "phase": '第4阶段：面向对象',
        "steps": [
            {
                "concept": 'Go 没有类，用结构体 + 方法：\n\n  type Person struct {\n      Name string\n      Age  int\n  }\n\n  func (p Person) Say() {              // 值接收者\n      fmt.Println(p.Name)\n  }\n  func (p *Person) Grow() {            // 指针接收者（可修改）\n      p.Age++\n  }\n\n  p := Person{Name: "小明", Age: 18}\n  p.Say()\n  p.Grow()\n\n字段大写为导出，小写为包内私有。',
                "example": 'package main\n\nimport "fmt"\n\ntype Person struct {\n\tName string\n\tAge  int\n}\n\nfunc (p Person) Introduce() {\n\tfmt.Printf("我叫%s，今年%d岁\\n", p.Name, p.Age)\n}\n\nfunc (p *Person) Grow() {\n\tp.Age++\n}\n\nfunc main() {\n\tp := Person{Name: "小明", Age: 18}\n\tp.Introduce()\n\tp.Grow()\n\tp.Introduce()\n}',
                "exercise": {
                    "description": '定义结构体 Dog{Name string, Age int}，方法 Bark() 输出 "XXX在叫"。',
                    "template": 'package main\n\nimport "fmt"\n\ntype Dog struct {\n\tName string\n\tAge  int\n}\n\nfunc (d Dog) Bark() {\n\t\n}\n\nfunc main() {\n\tDog{Name: "旺财", Age: 2}.Bark()\n}',
                    "sample_input": '',
                    "sample_output": '旺财在叫',
                },
            },
        ],
    },
    {
        "id": 6,
        "name": '接口与多态',
        "phase": '第4阶段：面向对象',
        "steps": [
            {
                "concept": '接口是方法集合，隐式实现（无需 implements）：\n\n  type Shape interface {\n      Area() float64\n  }\n\n  任何实现了 Area() 的类型都自动满足 Shape。\n\n空接口 interface{}（或 any）可装任意值。\n\n类型断言：v, ok := x.(T)',
                "example": 'package main\n\nimport "fmt"\n\ntype Shape interface {\n\tArea() float64\n}\n\ntype Rect struct{ W, H float64 }\n\nfunc (r Rect) Area() float64 { return r.W * r.H }\n\ntype Circle struct{ R float64 }\n\nfunc (c Circle) Area() float64 { return 3.14 * c.R * c.R }\n\nfunc main() {\n\tshapes := []Shape{Rect{2, 3}, Circle{1}}\n\tfor _, s := range shapes {\n\t\tfmt.Println(s.Area())\n\t}\n}',
                "exercise": {
                    "description": '定义接口 Animal 有 Sound() string，结构体 Cat 实现它返回 "喵"。',
                    "template": 'package main\n\nimport "fmt"\n\ntype Animal interface {\n\tSound() string\n}\n\ntype Cat struct{}\n\nfunc (c Cat) Sound() string {\n\t\n}\n\nfunc main() {\n\tvar a Animal = Cat{}\n\tfmt.Println(a.Sound())\n}',
                    "sample_input": '',
                    "sample_output": '喵',
                },
            },
        ],
    },
    {
        "id": 7,
        "name": '错误处理与defer',
        "phase": '第5阶段：错误处理与并发',
        "steps": [
            {
                "concept": 'Go 的错误处理是返回值风格：\n\n  f, err := os.Open("a.txt")\n  if err != nil {\n      log.Fatal(err)\n  }\n  defer f.Close()\n\ndefer 语句在函数返回前执行，常用于释放资源，后进先出。\n\n自定义错误：errors.New() / fmt.Errorf("%w", err)\npanic / recover 用于不可恢复错误。',
                "example": 'package main\n\nimport (\n\t"errors"\n\t"fmt"\n)\n\nfunc check(n int) error {\n\tif n < 0 {\n\t\treturn fmt.Errorf("数值不能为负: %d", n)\n\t}\n\treturn nil\n}\n\nfunc main() {\n\tdefer fmt.Println("结束")\n\tfmt.Println("开始")\n\tif err := check(-1); err != nil {\n\t\tfmt.Println("错误:", err)\n\t}\n\tfmt.Println(check(5))\n\terr := errors.New("自定义错误")\n\tfmt.Println(err)\n}',
                "exercise": {
                    "description": '编写函数 check(n int) error，n<0 时返回错误，并在 main 中输出该错误。',
                    "template": 'package main\n\nimport (\n\t"fmt"\n)\n\nfunc check(n int) error {\n\t\n}\n\nfunc main() {\n\tif err := check(-1); err != nil {\n\t\tfmt.Println(err)\n\t}\n}',
                    "sample_input": '',
                    "sample_output": '数值不能为负: -1',
                },
            },
        ],
    },
    {
        "id": 8,
        "name": 'goroutine 与 channel',
        "phase": '第5阶段：错误处理与并发',
        "steps": [
            {
                "concept": 'Go 的并发原语：\n\n  go func() { ... }()        // 启动 goroutine\n\n  ch := make(chan int)       // 无缓冲\n  ch := make(chan int, 10)   // 有缓冲\n  ch <- 1                    // 发送\n  v := <-ch                  // 接收\n  close(ch)\n\n  sync.WaitGroup 等待一组 goroutine\n  select 多路复用\n\n  数据竞争检测：go run -race main.go',
                "example": 'package main\n\nimport (\n\t"fmt"\n\t"sync"\n)\n\nfunc main() {\n\tvar wg sync.WaitGroup\n\tch := make(chan int, 3)\n\tfor i := 1; i <= 3; i++ {\n\t\twg.Add(1)\n\t\tgo func(n int) {\n\t\t\tdefer wg.Done()\n\t\t\tch <- n * n\n\t\t}(i)\n\t}\n\twg.Wait()\n\tclose(ch)\n\tsum := 0\n\tfor v := range ch {\n\t\tsum += v\n\t}\n\tfmt.Println(sum)\n}',
                "exercise": {
                    "description": '启动 3 个 goroutine 分别把 1、2、3 的平方送入 channel，求和输出。',
                    "template": 'package main\n\nimport (\n\t"fmt"\n\t"sync"\n)\n\nfunc main() {\n\tvar wg sync.WaitGroup\n\tch := make(chan int, 3)\n\t\n}',
                    "sample_input": '',
                    "sample_output": '14',
                },
            },
        ],
    },
]

PHASES_GO = ['第1阶段：Go基础入门', '第2阶段：控制流程', '第3阶段：函数与复合类型', '第4阶段：面向对象', '第5阶段：错误处理与并发']
