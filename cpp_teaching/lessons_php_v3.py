# -*- coding: utf-8 -*-
# PHP v3 课程

lessons_php_v3 = [
    {
        "id": 30,
        "name": 'Laravel 框架入门',
        "phase": '第8阶段：框架与工程实践',
        "steps": [
            {
                "concept": "Laravel 是最流行的 PHP 框架。\n\n  // routes/web.php\n  Route::get('/hello', function () {\n      return 'Hello';\n  });\n\n  // 控制器\n  php artisan make:controller UserController\n\n  // 模型\n  php artisan make:model User\n\n  composer create-project laravel/laravel myapp",
                "example": "<?php\n// Laravel 路由示例\nuse Illuminate\\Support\\Facades\\Route;\n\nRoute::get('/ping', function () {\n    return response()->json(['message' => 'pong']);\n});\n\nRoute::get('/user/{id}', function ($id) {\n    return '用户: ' . $id;\n});\n",
                "exercise": {
                    "description": '用 Laravel 路由定义 /ping 返回 JSON {message: pong}。\n\n🖥 本题需要在Laravel 工程中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": "<?php\nuse Illuminate\\Support\\Facades\\Route;\n\nRoute::get('/ping', function () {\n    \n});\n",
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 31,
        "name": 'RESTful API 设计',
        "phase": '第8阶段：框架与工程实践',
        "steps": [
            {
                "concept": 'REST API 设计规范：\n\n  GET    /users        列表\n  GET    /users/{id}   详情\n  POST   /users        创建\n  PUT    /users/{id}   更新\n  DELETE /users/{id}   删除\n\n  用 HTTP 状态码：200 成功、201 创建、400 参数错、404 未找到、500 服务器错\n  返回 JSON：json_encode + header("Content-Type: application/json")',
                "example": '<?php\nheader("Content-Type: application/json; charset=utf-8");\n$method = $_SERVER["REQUEST_METHOD"] ?? "GET";\n$users = [["id" => 1, "name" => "小明"]];\nif ($method === "GET") {\n    http_response_code(200);\n    echo json_encode($users, JSON_UNESCAPED_UNICODE);\n} elseif ($method === "POST") {\n    http_response_code(201);\n    echo json_encode(["created" => true]);\n} else {\n    http_response_code(405);\n    echo json_encode(["error" => "方法不允许"]);\n}\n',
                "exercise": {
                    "description": '根据请求方法：GET 返回用户 JSON，POST 返回 201，其他返回 405。\n\n🖥 本题需要在Web 服务器中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": '<?php\nheader("Content-Type: application/json");\n$method = $_SERVER["REQUEST_METHOD"];\n\n',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 32,
        "name": '测试 PHPUnit',
        "phase": '第9阶段：测试与质量',
        "steps": [
            {
                "concept": 'PHPUnit 是 PHP 标准测试框架。\n\n  composer require --dev phpunit/phpunit\n\n  class CalcTest extends TestCase {\n      public function testAdd() {\n          $this->assertEquals(3, add(1, 2));\n      }\n  }\n\n  ./vendor/bin/phpunit\n\n断言：assertEquals、assertTrue、assertCount、expectException',
                "example": '<?php\n// PHPUnit 测试示例\nuse PHPUnit\\Framework\\TestCase;\n\nclass CalcTest extends TestCase {\n    public function testAdd() {\n        $this->assertEquals(3, 1 + 2);\n    }\n\n    public function testCount() {\n        $this->assertCount(3, [1, 2, 3]);\n    }\n}\n',
                "exercise": {
                    "description": '编写 PHPUnit 测试，断言 1+2 等于 3。\n\n🖥 本题需要在配置了 PHPUnit 的本地工程中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": '<?php\nuse PHPUnit\\Framework\\TestCase;\n\nclass CalcTest extends TestCase {\n    \n}\n',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
]

PHASES_PHP_V3 = ['第8阶段：框架与工程实践', '第9阶段：测试与质量']
