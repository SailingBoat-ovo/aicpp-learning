# -*- coding: utf-8 -*-
# PHP 进阶课程

lessons_php_advanced = [
    {
        "id": 20,
        "name": 'PDO 数据库操作',
        "phase": '第6阶段：数据库与安全',
        "steps": [
            {
                "concept": 'PDO 是 PHP 访问数据库的统一接口。\n\n  $pdo = new PDO("mysql:host=localhost;dbname=test", $user, $pwd);\n  $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n\n  $stmt = $pdo->prepare("SELECT * FROM users WHERE id = ?");\n  $stmt->execute([$id]);\n  $rows = $stmt->fetchAll(PDO::FETCH_ASSOC);\n\n必须用预处理语句防 SQL 注入。',
                "example": '<?php\n$pdo = new PDO("sqlite::memory:");\n$pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n$pdo->exec("CREATE TABLE users(id INTEGER, name TEXT)");\n$stmt = $pdo->prepare("INSERT INTO users(id, name) VALUES(?, ?)");\n$stmt->execute([1, "小明"]);\n$stmt = $pdo->query("SELECT * FROM users");\nforeach ($stmt->fetchAll(PDO::FETCH_ASSOC) as $row) {\n    echo $row["name"] . "\\n";\n}\n',
                "exercise": {
                    "description": '用 PDO 连接 SQLite 内存库，建表并插入一条 name 为 Tom 的记录，查询输出。\n\n输出查询到的名字，例如：Tom',
                    "template": '<?php\n$pdo = new PDO("sqlite::memory:");\n$pdo->exec("CREATE TABLE t(id INTEGER, name TEXT)");\n\n',
                    "sample_input": '',
                    "sample_output": 'Tom',
                },
            },
        ],
    },
    {
        "id": 21,
        "name": '安全与表单验证',
        "phase": '第6阶段：数据库与安全',
        "steps": [
            {
                "concept": 'Web 安全要点：\n\n  XSS：输出时用 htmlspecialchars()\n  SQL 注入：用 PDO 预处理\n  CSRF：加 token 校验\n  密码：password_hash() / password_verify()\n\n输入验证：filter_var($email, FILTER_VALIDATE_EMAIL)\n  filter_var($ip, FILTER_VALIDATE_IP)',
                "example": '<?php\n$email = "test@example.com";\nif (filter_var($email, FILTER_VALIDATE_EMAIL)) {\n    echo "邮箱合法\\n";\n} else {\n    echo "邮箱非法\\n";\n}\n$pwd = "123456";\n$hash = password_hash($pwd, PASSWORD_DEFAULT);\necho (password_verify("123456", $hash) ? "密码正确" : "密码错误") . "\\n";\n$dirty = "<script>alert(1)</script>";\necho htmlspecialchars($dirty);\n',
                "exercise": {
                    "description": '用 filter_var 校验 "bad-email" 是否为合法邮箱，非法输出"邮箱非法"。',
                    "template": '<?php\n$email = "bad-email";\n\n',
                    "sample_input": '',
                    "sample_output": '邮箱非法',
                },
            },
        ],
    },
    {
        "id": 22,
        "name": 'Composer 与命名空间',
        "phase": '第6阶段：数据库与安全',
        "steps": [
            {
                "concept": '命名空间解决命名冲突：\n\n  namespace App\\Models;\n  class User {}\n  use App\\Models\\User;\n\nComposer 依赖管理：\n  composer init\n  composer require monolog/monolog\n  composer install\n\n  require __DIR__ . "/vendor/autoload.php";\n\nPSR-4 自动加载规范。',
                "example": '<?php\nnamespace App\\Models {\n    class User {\n        public function __construct(public string $name) {}\n    }\n}\n\nnamespace {\n    use App\\Models\\User;\n    $u = new User("小明");\n    echo $u->name;\n}\n',
                "exercise": {
                    "description": '在 namespace App 中定义类 A，并在全局命名空间使用它输出 "ok"。',
                    "template": '<?php\nnamespace App {\n    class A {\n        \n    }\n}\n',
                    "sample_input": '',
                    "sample_output": 'ok',
                },
            },
        ],
    },
    {
        "id": 23,
        "name": '常用算法与实战',
        "phase": '第7阶段：算法与实战',
        "steps": [
            {
                "concept": 'PHP 实现经典算法：\n\n  冒泡排序、快速排序\n  二分查找\n  递归（阶乘、斐波那契）',
                "example": '<?php\nfunction quickSort(array $a): array {\n    if (count($a) <= 1) return $a;\n    $p = $a[0];\n    $l = $r = [];\n    for ($i = 1; $i < count($a); $i++) {\n        if ($a[$i] < $p) $l[] = $a[$i];\n        else $r[] = $a[$i];\n    }\n    return array_merge(quickSort($l), [$p], quickSort($r));\n}\nprint_r(quickSort([5, 2, 9, 1, 7]));\n',
                "exercise": {
                    "description": "实现快速排序，对 [5, 2, 9, 1, 7] 排序后用 implode(' ', ...) 输出。\n\n输出：1 2 5 7 9",
                    "template": '<?php\n$a = [5, 2, 9, 1, 7];\n\n',
                    "sample_input": '',
                    "sample_output": '1 2 5 7 9',
                },
            },
        ],
    },
]

PHASES_PHP_ADVANCED = ['第6阶段：数据库与安全', '第7阶段：算法与实战']
