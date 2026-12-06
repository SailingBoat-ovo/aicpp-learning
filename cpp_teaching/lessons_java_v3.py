# -*- coding: utf-8 -*-
# Java v3 课程

lessons_java_v3 = [
    {
        "id": 30,
        "name": 'JDBC 数据库操作',
        "phase": '第8阶段：数据库与Web',
        "steps": [
            {
                "concept": 'JDBC 连接数据库四步：\n\n  1. 加载驱动 Class.forName(...)\n  2. 获取连接 DriverManager.getConnection(url, user, pwd)\n  3. 执行 SQL（Statement / PreparedStatement）\n  4. 处理结果集 ResultSet\n\n务必用 PreparedStatement 防 SQL 注入。',
                "example": 'import java.sql.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        String url = "jdbc:sqlite:test.db";\n        try (Connection conn = DriverManager.getConnection(url);\n             Statement st = conn.createStatement()) {\n            st.execute("CREATE TABLE IF NOT EXISTS t(id INT, name TEXT)");\n            System.out.println("表已创建");\n        } catch (Exception e) {\n            System.out.println("连接失败:" + e.getMessage());\n        }\n    }\n}',
                "exercise": {
                    "description": '用 JDBC 连接 SQLite，创建一张 users 表（id、name），输出"表已创建"。\n\n🖥 本题需要在安装了 JDK 与 SQLite JDBC 驱动的本地工程中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": 'import java.sql.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 31,
        "name": 'Spring Boot 入门',
        "phase": '第9阶段：框架与工程化',
        "steps": [
            {
                "concept": 'Spring Boot 是主流 Java Web 框架。\n\n  @RestController\n  public class HelloController {\n      @GetMapping("/hello")\n      public String hello() { return "Hello"; }\n  }\n\n  @SpringBootApplication\n  public class App {\n      public static void main(String[] a) {\n          SpringApplication.run(App.class, a);\n      }\n  }\n\n启动后访问 http://localhost:8080/hello',
                "example": '// 需要 Spring Boot 依赖，此处展示结构\nimport org.springframework.web.bind.annotation.*;\nimport org.springframework.boot.*;\nimport org.springframework.boot.autoconfigure.*;\n\n@SpringBootApplication\n@RestController\npublic class App {\n    public static void main(String[] args) {\n        SpringApplication.run(App.class, args);\n    }\n    @GetMapping("/hello")\n    public String hello() {\n        return "Hello Spring";\n    }\n}',
                "exercise": {
                    "description": '编写一个 @RestController，提供 /ping 接口返回 "pong"。\n\n🖥 本题需要在Spring Boot 工程（IDEA / Maven）中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": 'import org.springframework.web.bind.annotation.*;\n\n@RestController\npublic class PingController {\n    \n}',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 32,
        "name": '设计模式',
        "phase": '第9阶段：框架与工程化',
        "steps": [
            {
                "concept": '常用设计模式：\n\n  单例：一个类只允许一个实例（饿汉/懒汉/枚举）\n  工厂：用工厂方法创建对象，隐藏 new\n  观察者：对象状态变化时通知依赖者\n  策略：把算法封装成可替换的类\n\nJava 中枚举是实现单例的最佳方式。',
                "example": 'public class Main {\n    enum Singleton {\n        INSTANCE;\n        int value = 0;\n    }\n    public static void main(String[] args) {\n        Singleton a = Singleton.INSTANCE;\n        Singleton b = Singleton.INSTANCE;\n        a.value = 42;\n        System.out.println(b.value);\n        System.out.println(a == b);\n    }\n}',
                "exercise": {
                    "description": '用枚举实现单例，设置并读取一个字段，验证两次取得的是同一实例。',
                    "template": 'public class Main {\n    enum Singleton {\n        INSTANCE;\n        int value = 0;\n    }\n    public static void main(String[] args) {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '42\ntrue',
                },
            },
        ],
    },
    {
        "id": 33,
        "name": '单元测试 JUnit',
        "phase": '第10阶段：测试与质量',
        "steps": [
            {
                "concept": 'JUnit 5 基本用法：\n\n  import org.junit.jupiter.api.Test;\n  import static org.junit.jupiter.api.Assertions.*;\n\n  class CalcTest {\n      @Test\n      void testAdd() {\n          assertEquals(3, Calc.add(1, 2));\n      }\n  }\n\n常用断言：assertEquals、assertTrue、assertThrows、assertNotNull',
                "example": '// JUnit 测试示例（需 JUnit 依赖）\nimport org.junit.jupiter.api.Test;\nimport static org.junit.jupiter.api.Assertions.*;\n\npublic class CalcTest {\n    static int add(int a, int b) { return a + b; }\n\n    @Test\n    void testAdd() {\n        assertEquals(3, add(1, 2));\n        assertTrue(add(0, 0) == 0);\n    }\n}',
                "exercise": {
                    "description": '为加法方法编写 JUnit 测试，断言 1+2 等于 3。\n\n🖥 本题需要在配置了 JUnit 的本地工程中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": 'import org.junit.jupiter.api.Test;\nimport static org.junit.jupiter.api.Assertions.*;\n\npublic class CalcTest {\n    @Test\n    void testAdd() {\n        \n    }\n}',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
]

PHASES_JAVA_V3 = ['第8阶段：数据库与Web', '第9阶段：框架与工程化', '第10阶段：测试与质量']
