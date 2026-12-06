# -*- coding: utf-8 -*-
# PHP 基础课程

lessons_php = [
    {
        "id": 0,
        "name": '第一个PHP程序',
        "phase": '第1阶段：PHP基础入门',
        "steps": [
            {
                "concept": 'PHP 代码嵌入在 <?php ... ?> 标签中。\n\n  <?php\n  echo "Hello, World!";\n  ?>\n\n运行：php main.php\n\necho 可输出多个值；print 只能输出一个。\n语句必须以分号 ; 结尾。',
                "example": '<?php\necho "Hello, World!";\n',
                "exercise": {
                    "description": '输出 Hello, World!',
                    "template": '<?php\n\n',
                    "sample_input": '',
                    "sample_output": 'Hello, World!',
                },
            },
            {
                "concept": '变量与输出：\n\n  $name = "小明";        // 变量以 $ 开头\n  echo $name;\n  print $name;\n  echo "你好, $name";     // 双引号内插值\n  echo \'你好, $name\';     // 单引号不插值\n\n  var_dump($x);           // 打印类型和值\n  print_r($arr);',
                "example": '<?php\n$name = "小明";\n$age = 18;\necho "我叫$name，今年$age岁\\n";\necho \'我叫$name\\n\';\nvar_dump($age);\n',
                "exercise": {
                    "description": '定义变量 city 为 "北京" 并 echo 输出。',
                    "template": '<?php\n\n',
                    "sample_input": '',
                    "sample_output": '北京',
                },
            },
        ],
    },
    {
        "id": 1,
        "name": '数据类型与运算符',
        "phase": '第1阶段：PHP基础入门',
        "steps": [
            {
                "concept": 'PHP 数据类型：\n\n  string、int、float、bool、array、object、null\n\n  弱类型语言，自动转换。\n  gettype($x)、is_int()、is_string()\n  强制转换：(int)$x、(string)$x\n\n数组：\n  $a = [1, 2, 3];              // 索引数组\n  $m = ["name" => "小明"];     // 关联数组',
                "example": '<?php\n$a = 42;\n$b = 3.14;\n$c = "文本";\n$d = true;\necho gettype($a) . "\\n";\necho gettype($b) . "\\n";\necho gettype($c) . "\\n";\n$arr = [1, 2, 3];\necho count($arr) . "\\n";\n$m = ["name" => "小明", "age" => 18];\necho $m["name"] . "\\n";\n',
                "exercise": {
                    "description": '定义关联数组 ["a" => 1, "b" => 2]，输出 a 的值。',
                    "template": '<?php\n$m = ;\necho $m["a"];\n',
                    "sample_input": '',
                    "sample_output": '1',
                },
            },
            {
                "concept": '运算符：\n\n  算术 + - * / %  ** \n  比较 == ==  != === !=\n  逻辑 && || !  and or\n  字符串连接用 .   （点号）\n  三元 ? : 、空合并 ??\n\n  注意：== 松散比较（会转换类型），=== 严格比较。',
                "example": '<?php\necho 5 % 2 . "\\n";\necho "值:" . 42 . "\\n";\necho (1 == "1") ? "相等" : "不等";\necho "\\n";\necho (1 === "1") ? "相等" : "不等";\necho "\\n";\n$name = "小明";\necho "你好, " . $name;\n',
                "exercise": {
                    "description": '用 . 连接字符串 "Hello" 和 "World" 并输出（中间加空格）。',
                    "template": '<?php\n\n',
                    "sample_input": '',
                    "sample_output": 'Hello World',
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
                "concept": '条件：\n\n  if (cond) {\n  } elseif (cond) {\n  } else {\n  }\n\n  switch ($x) {\n      case 1:\n          break;\n      default:\n  }\n\n  替代语法（模板中常用）：if (): ... endif;',
                "example": '<?php\n$score = 85;\nif ($score >= 90) {\n    echo "优秀";\n} elseif ($score >= 60) {\n    echo "及格";\n} else {\n    echo "不及格";\n}\necho "\\n";\n$day = 3;\nswitch ($day) {\n    case 1:\n        echo "周一";\n        break;\n    case 3:\n        echo "周三";\n        break;\n    default:\n        echo "其他";\n}\n',
                "exercise": {
                    "description": '判断 85 分：>=90 优秀，>=60 及格，否则不及格。',
                    "template": '<?php\n$score = 85;\n\n',
                    "sample_input": '',
                    "sample_output": '及格',
                },
            },
            {
                "concept": '循环：\n\n  for ($i = 0; $i < 5; $i++) { }\n  while (cond) { }\n  do { } while (cond);\n  foreach ($arr as $v) { }\n  foreach ($arr as $k => $v) { }\n\n  break / continue',
                "example": '<?php\nfor ($i = 1; $i <= 5; $i++) {\n    echo $i . " ";\n}\necho "\\n";\n$arr = [3, 1, 4];\nforeach ($arr as $v) {\n    echo $v . " ";\n}\necho "\\n";\n$m = ["a" => 1, "b" => 2];\nforeach ($m as $k => $v) {\n    echo "$k=$v\\n";\n}\n',
                "exercise": {
                    "description": '用 for 循环输出 1 到 5（空格分隔）。',
                    "template": '<?php\n\n',
                    "sample_input": '',
                    "sample_output": '1 2 3 4 5',
                },
            },
        ],
    },
    {
        "id": 3,
        "name": '函数',
        "phase": '第3阶段：函数与数组',
        "steps": [
            {
                "concept": '函数定义：\n\n  function add($a, $b) {\n      return $a + $b;\n  }\n\n  默认参数：function f($x = 1) {}\n  可变参数：function f(...$args) {}\n  类型声明：function f(int $a): int {}\n  引用传参：function f(&$x) { $x++; }\n\n  PHP 有大量内置函数，也可用闭包 function() use ($x) {}',
                "example": '<?php\nfunction add($a, $b) {\n    return $a + $b;\n}\nfunction greet($name = "访客") {\n    return "你好, $name";\n}\nfunction sumAll(...$nums) {\n    return array_sum($nums);\n}\nfunction inc(&$x) {\n    $x++;\n}\necho add(1, 2) . "\\n";\necho greet("小明") . "\\n";\necho sumAll(1, 2, 3, 4) . "\\n";\n$n = 5;\ninc($n);\necho $n . "\\n";\n',
                "exercise": {
                    "description": '编写函数 square($n) 返回平方，输出 square(5)。',
                    "template": '<?php\nfunction square($n) {\n    \n}\necho square(5);\n',
                    "sample_input": '',
                    "sample_output": '25',
                },
            },
        ],
    },
    {
        "id": 4,
        "name": '数组函数',
        "phase": '第3阶段：函数与数组',
        "steps": [
            {
                "concept": 'PHP 数组是核心数据结构，函数极多：\n\n  count($a)            元素个数\n  array_push($a, $v)   追加\n  array_pop($a)        弹出末尾\n  array_merge($a, $b)  合并\n  array_keys/values\n  in_array($v, $a)     是否存在\n  array_search($v, $a) 找键\n  sort($a) / rsort($a)\n  array_map($fn, $a)\n  array_filter($a, $fn)\n  array_reduce($a, $fn, $init)\n  implode($sep, $a)\n  explode($sep, $s)',
                "example": '<?php\n$a = [5, 2, 8];\nsort($a);\nprint_r($a);\necho count($a) . "\\n";\necho implode("-", $a) . "\\n";\n$parts = explode(",", "a,b,c");\necho count($parts) . "\\n";\n$doubled = array_map(fn($x) => $x * 2, $a);\nprint_r($doubled);\n$sum = array_reduce($a, fn($c, $x) => $c + $x, 0);\necho $sum . "\\n";\n',
                "exercise": {
                    "description": '用 array_map 把 [1,2,3] 每个元素乘 2，用 implode 输出。',
                    "template": '<?php\n$a = [1, 2, 3];\n\n',
                    "sample_input": '',
                    "sample_output": '2,4,6',
                },
            },
        ],
    },
    {
        "id": 5,
        "name": '面向对象',
        "phase": '第4阶段：面向对象',
        "steps": [
            {
                "concept": '类与对象：\n\n  class Person {\n      public string $name;\n      private int $age;\n      public function __construct($name, $age) {\n          $this->name = $name;\n          $this->age = $age;\n      }\n      public function say(): string {\n          return "我叫" . $this->name;\n      }\n  }\n  $p = new Person("小明", 18);\n  echo $p->say();\n\n  继承：class Dog extends Animal，用 parent:: 调用父类。',
                "example": '<?php\nclass Person {\n    public string $name;\n    private int $age;\n\n    public function __construct(string $name, int $age) {\n        $this->name = $name;\n        $this->age = $age;\n    }\n\n    public function introduce(): string {\n        return "我叫{$this->name}，今年{$this->age}岁";\n    }\n}\n\n$p = new Person("小明", 18);\necho $p->introduce();\n',
                "exercise": {
                    "description": '定义类 Dog，属性 name，方法 bark() 返回 "XXX在叫"，实例化并输出。',
                    "template": '<?php\nclass Dog {\n    public $name;\n\n    public function __construct($name) {\n        $this->name = $name;\n    }\n\n    public function bark() {\n        \n    }\n}\n\n$d = new Dog("旺财");\necho $d->bark();\n',
                    "sample_input": '',
                    "sample_output": '旺财在叫',
                },
            },
        ],
    },
    {
        "id": 6,
        "name": '继承与接口',
        "phase": '第4阶段：面向对象',
        "steps": [
            {
                "concept": '继承：\n\n  class Dog extends Animal {\n      public function speak() {\n          parent::speak();\n          echo "汪";\n      }\n  }\n\n接口：interface 定义方法签名，implements 实现。\n抽象类：abstract class，不能实例化。\n访问修饰符：public / protected / private\n多态：父类类型可以指向子类对象。',
                "example": '<?php\ninterface Shape {\n    public function area(): float;\n}\n\nclass Rect implements Shape {\n    public function __construct(private float $w, private float $h) {}\n    public function area(): float {\n        return $this->w * $this->h;\n    }\n}\n\nclass Circle implements Shape {\n    public function __construct(private float $r) {}\n    public function area(): float {\n        return 3.14 * $this->r * $this->r;\n    }\n}\n\n$shapes = [new Rect(2, 3), new Circle(1)];\nforeach ($shapes as $s) {\n    echo $s->area() . "\\n";\n}\n',
                "exercise": {
                    "description": '定义接口 Animal 有方法 sound()，类 Cat 实现返回 "喵"。',
                    "template": '<?php\ninterface Animal {\n    public function sound(): string;\n}\n\nclass Cat implements Animal {\n    public function sound(): string {\n        \n    }\n}\n\n$c = new Cat();\necho $c->sound();\n',
                    "sample_input": '',
                    "sample_output": '喵',
                },
            },
        ],
    },
    {
        "id": 7,
        "name": '表单与超全局变量',
        "phase": '第5阶段：Web开发与实战',
        "steps": [
            {
                "concept": 'PHP 常用于 Web 后端。超全局变量：\n\n  $_GET     查询参数\n  $_POST    表单提交\n  $_SERVER  服务器信息\n  $_SESSION 会话\n  $_COOKIE  Cookie\n  $_FILES   上传文件\n\n  echo $_GET["name"];\n  isset() / empty() 判断\n\n  htmlspecialchars() 防 XSS',
                "example": '<?php\n// 模拟请求参数\n$_GET[\'name\'] = \'小明\';\nif (isset($_GET[\'name\'])) {\n    $name = htmlspecialchars($_GET[\'name\']);\n    echo "你好, $name";\n} else {\n    echo "缺少参数";\n}\n',
                "exercise": {
                    "description": '用 $_GET 读取 name 参数，输出 "你好,该值"，没有参数时输出"缺少参数"。\n\n🖥 本题需要在Web 服务器（php -S localhost:8000 后访问 /?name=Tom）中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": "<?php\n$_GET['name'] = 'Tom';\nif (isset($_GET['name'])) {\n    \n} else {\n    echo '缺少参数';\n}\n",
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 8,
        "name": '文件与JSON',
        "phase": '第5阶段：Web开发与实战',
        "steps": [
            {
                "concept": '文件操作：\n\n  $s = file_get_contents("a.txt");\n  file_put_contents("b.txt", "内容");\n  $lines = file("a.txt");      // 按行读入数组\n  fopen / fwrite / fclose\n\nJSON：\n  json_encode($arr);\n  json_decode($str, true);',
                "example": '<?php\n$data = ["name" => "小明", "age" => 18];\n$json = json_encode($data, JSON_UNESCAPED_UNICODE);\necho $json . "\\n";\n$back = json_decode($json, true);\necho $back["name"] . "\\n";\n$p = __DIR__ . "/_demo.txt";\nfile_put_contents($p, "第一行\\n第二行");\n$lines = file($p);\necho count($lines) . "\\n";\nunlink($p);\n',
                "exercise": {
                    "description": '把数组 ["a"=>1] 编码为 JSON 并输出。',
                    "template": '<?php\n$arr = ["a" => 1];\n\n',
                    "sample_input": '',
                    "sample_output": '{"a":1}',
                },
            },
        ],
    },
]

PHASES_PHP = ['第1阶段：PHP基础入门', '第2阶段：控制流程', '第3阶段：函数与数组', '第4阶段：面向对象', '第5阶段：Web开发与实战']
