# -*- coding: utf-8 -*-
# Go v3 课程

lessons_go_v3 = [
    {
        "id": 30,
        "name": 'Web 框架 Gin',
        "phase": '第9阶段：Web开发',
        "steps": [
            {
                "concept": 'Gin 是最流行的 Go Web 框架。\n\n  r := gin.Default()\n  r.GET("/hello", func(c *gin.Context) {\n      c.JSON(200, gin.H{"msg": "hi"})\n  })\n  r.Run(":8080")\n\n  c.Param("id")       路径参数\n  c.Query("k")        查询参数\n  c.ShouldBindJSON()  绑定请求体',
                "example": '// 需 go get github.com/gin-gonic/gin\npackage main\n\nimport "github.com/gin-gonic/gin"\n\nfunc main() {\n\tr := gin.Default()\n\tr.GET("/ping", func(c *gin.Context) {\n\t\tc.JSON(200, gin.H{"message": "pong"})\n\t})\n\tr.Run(":8080")\n}',
                "exercise": {
                    "description": '用 Gin 定义 /ping 返回 JSON {"message":"pong"}。\n\n🖥 本题需要在本地 Go 工程（需 go get github.com/gin-gonic/gin）中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": 'package main\n\nimport "github.com/gin-gonic/gin"\n\nfunc main() {\n\t\n}',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 31,
        "name": '数据库操作 GORM',
        "phase": '第9阶段：Web开发',
        "steps": [
            {
                "concept": 'GORM 是 Go 的 ORM 库。\n\n  db, err := gorm.Open(sqlite.Open("test.db"), &gorm.Config{})\n  db.AutoMigrate(&User{})\n  db.Create(&u)\n  db.First(&u, 1)\n  db.Where("age > ?", 18).Find(&users)',
                "example": '// 需 go get gorm.io/gorm gorm.io/driver/sqlite\npackage main\n\nimport (\n\t"fmt"\n\t"gorm.io/driver/sqlite"\n\t"gorm.io/gorm"\n)\n\ntype User struct {\n\tID   uint\n\tName string\n\tAge  int\n}\n\nfunc main() {\n\tdb, _ := gorm.Open(sqlite.Open("test.db"), &gorm.Config{})\n\tdb.AutoMigrate(&User{})\n\tdb.Create(&User{Name: "小明", Age: 18})\n\tvar u User\n\tdb.First(&u, 1)\n\tfmt.Println(u.Name)\n}',
                "exercise": {
                    "description": '用 GORM 定义 User 模型，插入一条记录并查询输出其 Name。\n\n🖥 本题需要在本地 Go 工程（需 go get gorm.io/gorm gorm.io/driver/sqlite）中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": 'package main\n\nimport (\n\t"fmt"\n\t"gorm.io/driver/sqlite"\n\t"gorm.io/gorm"\n)\n\ntype User struct {\n\tID   uint\n\tName string\n}\n\nfunc main() {\n\t\n}',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
    {
        "id": 32,
        "name": '测试与基准',
        "phase": '第10阶段：测试与质量',
        "steps": [
            {
                "concept": 'Go 内置测试：\n\n  // calc_test.go\n  func TestAdd(t *testing.T) {\n      if add(1,2) != 3 {\n          t.Errorf("期望3")\n      }\n  }\n\n  go test ./...\n  go test -v\n  go test -bench=.\n  go test -cover',
                "example": 'package main\n\nimport "testing"\n\nfunc add(a, b int) int { return a + b }\n\nfunc TestAdd(t *testing.T) {\n\tif got := add(1, 2); got != 3 {\n\t\tt.Errorf("add(1,2) = %d, 期望 3", got)\n\t}\n}\n\nfunc BenchmarkAdd(b *testing.B) {\n\tfor i := 0; i < b.N; i++ {\n\t\tadd(1, 2)\n\t}\n}',
                "exercise": {
                    "description": '为 add 函数编写测试，断言 add(1,2)==3。\n\n🖥 本题需要在本地终端（go test）中运行，程序内只做代码提交记录；请在本地验证效果。',
                    "template": 'package main\n\nimport "testing"\n\nfunc add(a, b int) int { return a + b }\n\nfunc TestAdd(t *testing.T) {\n\t\n}',
                    "sample_input": '',
                    "sample_output": '',
                    "manual": True,
                },
            },
        ],
    },
]

PHASES_GO_V3 = ['第9阶段：Web开发', '第10阶段：测试与质量']
