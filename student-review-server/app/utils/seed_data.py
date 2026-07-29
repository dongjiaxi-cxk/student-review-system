from sqlalchemy.orm import Session
from app.models.user import User
from app.models.course import Course
from app.models.question import Question
from app.models.exam import Exam, ExamQuestion
from app.utils.auth import hash_password


def seed_initial_data(db: Session):
    # Check if data already exists
    if db.query(User).count() > 0:
        return

    # Create admin user
    admin = User(
        username="admin",
        password=hash_password("admin123"),
        role="admin",
        email="admin@example.com",
    )
    db.add(admin)

    # Create a test student
    student = User(
        username="student",
        password=hash_password("123456"),
        role="student",
        email="student@example.com",
    )
    db.add(student)
    db.flush()

    # Create courses
    courses_data = [
        ("计算机组成原理", "计算机硬件系统的基本组成和工作原理"),
        ("操作系统", "操作系统的基本概念、原理和方法"),
        ("数据结构", "数据的逻辑结构、存储结构及算法"),
        ("数据库原理", "数据库系统的基本原理和技术"),
    ]
    courses = []
    for name, desc in courses_data:
        c = Course(name=name, description=desc)
        db.add(c)
        courses.append(c)
    db.flush()

    # Seed questions for each course
    _seed_questions(db, courses)

    db.commit()


def _seed_questions(db: Session, courses: list):
    # Course 0: 计算机组成原理
    questions_c0 = [
        ("single", "第一章", "冯·诺依曼计算机的基本工作方式是？", "A. 控制流驱动方式", "B. 数据流驱动方式", "C. 需求驱动方式", "D. 中断驱动方式", "A", "冯·诺依曼计算机按照存储程序的原理工作，以控制流驱动的方式顺序执行指令。", 2),
        ("single", "第一章", "计算机中最核心的部件是？", "A. 运算器", "B. 控制器", "C. CPU", "D. 存储器", "C", "CPU（中央处理器）是计算机最核心的部件，包含运算器和控制器。", 1),
        ("single", "第二章", "在补码表示中，8位二进制数能表示的十进制数范围是？", "A. -128~+127", "B. -127~+127", "C. -128~+128", "D. -127~+128", "A", "8位补码能表示-128到+127，共256个数。", 3),
        ("judge", "第一章", "计算机的主存储器断电后数据不会丢失。", "A. 正确", "B. 错误", None, None, "B", "主存储器（RAM）是易失性存储器，断电后数据丢失。ROM断电后不丢失但ROM不是主存。", 2),
        ("multi", "第二章", "以下属于输出设备的有？", "A. 显示器", "B. 打印机", "C. 键盘", "D. 绘图仪", "ABD", "显示器、打印机、绘图仪都是输出设备，键盘是输入设备。", 2),
        ("single", "第三章", "Cache的地址映象方式中，冲突率最低的是？", "A. 直接映射", "B. 全相联映射", "C. 组相联映射", "D. 段页式映射", "B", "全相联映射的灵活性最大，冲突率最低，但硬件实现复杂。", 3),
        ("judge", "第三章", "虚拟存储器是利用主存的容量来扩大程序员可用的地址空间。", "A. 正确", "B. 错误", None, None, "B", "虚拟存储器是利用辅存（硬盘）的容量来扩大可用的地址空间。", 3),
        ("single", "第四章", "RISC的含义是？", "A. 复杂指令集计算机", "B. 精简指令集计算机", "C. 并行处理计算机", "D. 分布式计算机", "B", "RISC是Reduced Instruction Set Computer的缩写，即精简指令集计算机。", 1),
        ("multi", "第一章", "冯·诺依曼体系结构的五大部件包括？", "A. 运算器", "B. 控制器", "C. 编译器", "D. 输入设备", "ABD", "冯·诺依曼体系结构包括运算器、控制器、存储器、输入设备和输出设备五大部件。", 2),
        ("single", "第四章", "指令流水线中，数据冒险的解决方法不包括？", "A. 数据旁路", "B. 插入气泡", "C. 分支预测", "D. 编译器优化", "C", "分支预测是解决控制冒险的方法，不是解决数据冒险的方法。", 4),
    ]
    for q in questions_c0:
        db.add(Question(course_id=courses[0].id, type=q[0], chapter=q[1], content=q[2],
                        option_a=q[3], option_b=q[4], option_c=q[5], option_d=q[6],
                        answer=q[7], analysis=q[8], difficulty=q[9]))

    # Course 1: 操作系统
    questions_c1 = [
        ("single", "第一章", "操作系统的主要功能不包括？", "A. 处理器管理", "B. 存储管理", "C. 程序设计", "D. 文件管理", "C", "操作系统负责处理器管理、存储管理、文件管理、设备管理等，程序设计不是OS的功能。", 1),
        ("single", "第二章", "进程和程序的根本区别是？", "A. 静态和动态特征", "B. 是否被调入内存", "C. 是否具有就绪、运行和阻塞三种状态", "D. 是否占有处理机", "A", "进程是动态的，程序是静态的，这是它们的根本区别。", 2),
        ("judge", "第二章", "一个进程可以创建多个线程。", "A. 正确", "B. 错误", None, None, "A", "一个进程可以包含多个线程，线程是进程内的执行单元。", 1),
        ("single", "第三章", "银行家算法是用于解决什么问题的？", "A. 进程调度", "B. 死锁避免", "C. 内存分配", "D. 磁盘调度", "B", "银行家算法是一种死锁避免算法，通过安全性检查来决定是否分配资源。", 3),
        ("multi", "第二章", "进程同步的机制包括？", "A. 信号量", "B. 管程", "C. 消息传递", "D. 管道", "ABC", "信号量、管程和消息传递都是进程同步的机制。", 3),
        ("single", "第四章", "页面置换算法中，理论上最优的算法是？", "A. FIFO", "B. LRU", "C. OPT", "D. Clock", "C", "OPT（最佳置换算法）淘汰将来最长时间不使用的页面，是最优的但无法实际实现。", 2),
        ("judge", "第四章", "虚拟内存的大小受到物理内存大小的限制。", "A. 正确", "B. 错误", None, None, "B", "虚拟内存的大小受计算机地址位数（地址空间）的限制，而非物理内存大小。", 3),
        ("single", "第五章", "磁盘调度算法SCAN又称为？", "A. 先来先服务", "B. 最短寻道优先", "C. 电梯算法", "D. 循环扫描", "C", "SCAN算法又称电梯算法，磁头在一个方向上移动并服务所有请求，到达端点后反向。", 2),
        ("single", "第一章", "以下哪个不是操作系统的基本特征？", "A. 并发", "B. 共享", "C. 虚拟", "D. 交换", "D", "操作系统四大基本特征：并发、共享、虚拟、异步。交换不是基本特征。", 2),
        ("multi", "第三章", "产生死锁的必要条件包括？", "A. 互斥条件", "B. 请求和保持", "C. 不剥夺", "D. 循环等待", "ABCD", "产生死锁需要同时满足四个必要条件：互斥、请求和保持、不剥夺、循环等待。", 2),
    ]
    for q in questions_c1:
        db.add(Question(course_id=courses[1].id, type=q[0], chapter=q[1], content=q[2],
                        option_a=q[3], option_b=q[4], option_c=q[5], option_d=q[6],
                        answer=q[7], analysis=q[8], difficulty=q[9]))

    # Course 2: 数据结构
    questions_c2 = [
        ("single", "第一章", "算法的时间复杂度是指？", "A. 执行算法所需要的时间", "B. 执行算法所需要的计算工作量", "C. 算法程序的长度", "D. 算法的难易程度", "B", "时间复杂度表示算法执行所需要的计算工作量，通常用大O表示法。", 1),
        ("single", "第二章", "在一个单链表中，若要在指针p所指结点后插入一个由指针s指向的新结点，则应执行？", "A. s->next=p->next; p->next=s;", "B. p->next=s; s->next=p->next;", "C. p->next=s; p=s;", "D. s->next=p; p->next=s;", "A", "先将s的next指向p的下一个结点，再将p的next指向s，这样不会丢失后续结点。", 2),
        ("judge", "第三章", "栈是一种先进先出(FIFO)的线性表。", "A. 正确", "B. 错误", None, None, "B", "栈是先进后出(LIFO)的线性表，队列才是先进先出(FIFO)的线性表。", 1),
        ("single", "第四章", "完全二叉树的第k层最多有多少个结点？", "A. 2^k", "B. 2^(k-1)", "C. 2k", "D. k^2", "B", "二叉树第k层最多有2^(k-1)个结点（设根节点在第1层）。", 2),
        ("multi", "第五章", "以下属于稳定的排序算法有？", "A. 冒泡排序", "B. 快速排序", "C. 插入排序", "D. 归并排序", "ACD", "冒泡排序、插入排序和归并排序是稳定排序，快速排序是不稳定排序。", 3),
        ("single", "第四章", "二叉排序树的中序遍历结果是？", "A. 递减序列", "B. 递增序列", "C. 先序序列", "D. 层次序列", "B", "二叉排序树的中序遍历结果是一个递增有序序列。", 2),
        ("single", "第六章", "散列表中，处理冲突的两种主要方法是？", "A. 开放定址法和链地址法", "B. 线性探测和二次探测", "C. 直接法和间接法", "D. 除留余数法和数字分析法", "A", "处理冲突的两大方法：开放定址法（包括线性探测、二次探测等）和链地址法。", 2),
        ("judge", "第二章", "双向链表可以在O(1)时间内删除已知结点。", "A. 正确", "B. 错误", None, None, "A", "双向链表已知结点可以直接通过修改前后指针来删除，时间复杂度为O(1)。", 3),
        ("single", "第五章", "快速排序的平均时间复杂度是？", "A. O(n)", "B. O(nlogn)", "C. O(n²)", "D. O(logn)", "B", "快速排序的平均时间复杂度为O(nlogn)，最坏情况为O(n²)。", 2),
        ("single", "第三章", "用两个栈模拟队列的出队操作，当栈S1为空且栈S2也为空时，说明？", "A. 需要等待", "B. 队列为空", "C. 需要重新初始化", "D. 系统出错", "B", "两个栈都为空说明队列中没有元素。", 3),
    ]
    for q in questions_c2:
        db.add(Question(course_id=courses[2].id, type=q[0], chapter=q[1], content=q[2],
                        option_a=q[3], option_b=q[4], option_c=q[5], option_d=q[6],
                        answer=q[7], analysis=q[8], difficulty=q[9]))

    # Course 3: 数据库原理
    questions_c3 = [
        ("single", "第一章", "数据库系统的核心是？", "A. 数据库", "B. 数据库管理系统", "C. 数据模型", "D. 软件工具", "B", "数据库管理系统（DBMS）是数据库系统的核心，负责数据的组织、存储和管理。", 1),
        ("single", "第二章", "关系模型中，一个关系对应一个？", "A. 元组", "B. 属性", "C. 二维表", "D. 数据库", "C", "关系模型中一个关系就是一个二维表。", 1),
        ("judge", "第二章", "关系数据库中的基本表都是规范化的，即每个属性都是不可再分的数据项。", "A. 正确", "B. 错误", None, None, "A", "第一范式(1NF)要求关系中的每个属性都是不可再分的数据项。", 2),
        ("single", "第三章", "SQL语句中，用于修改表结构的是？", "A. ALTER TABLE", "B. UPDATE TABLE", "C. MODIFY TABLE", "D. CHANGE TABLE", "A", "ALTER TABLE用于修改已存在的表结构，如添加、删除或修改列。", 2),
        ("multi", "第四章", "数据库的并发控制方法包括？", "A. 封锁", "B. 时间戳", "C. 乐观控制法", "D. 多版本并发控制", "ABCD", "封锁、时间戳、乐观控制法和多版本并发控制都是并发控制的方法。", 3),
        ("single", "第三章", "SELECT语句中用于消除重复行的关键字是？", "A. ALL", "B. DISTINCT", "C. UNIQUE", "D. GROUP", "B", "DISTINCT关键字用于消除SELECT查询结果中的重复行。", 1),
        ("single", "第四章", "事务的ACID特性中，I代表？", "A. 原子性", "B. 一致性", "C. 隔离性", "D. 持久性", "C", "ACID：Atomicity原子性、Consistency一致性、Isolation隔离性、Durability持久性。", 2),
        ("judge", "第五章", "数据库设计的需求分析阶段主要任务是调查、收集和分析用户的数据需求。", "A. 正确", "B. 错误", None, None, "A", "需求分析阶段的任务就是全面了解用户的需求，包括数据需求、处理需求等。", 1),
        ("single", "第三章", "视图是一个虚表，其数据来源于？", "A. 视图本身", "B. 基本表或其他视图", "C. 临时表", "D. 索引", "B", "视图是虚表，其数据来源于基本表或其他视图，不实际存储数据。", 2),
        ("multi", "第五章", "概念模型(ER模型)的基本要素包括？", "A. 实体", "B. 属性", "C. 联系", "D. 关键字", "ABC", "ER模型的基本要素是实体、属性和联系。关键字是关系模型中的概念。", 2),
    ]
    for q in questions_c3:
        db.add(Question(course_id=courses[3].id, type=q[0], chapter=q[1], content=q[2],
                        option_a=q[3], option_b=q[4], option_c=q[5], option_d=q[6],
                        answer=q[7], analysis=q[8], difficulty=q[9]))

    db.flush()

    # Create a sample exam for course 2 (数据结构)
    exam = Exam(name="数据结构期中测试", course_id=courses[2].id, duration=30, total_score=50)
    db.add(exam)
    db.flush()

    # Add first 10 questions to exam
    exam_questions = db.query(Question).filter(Question.course_id == courses[2].id).limit(10).all()
    for q in exam_questions:
        db.add(ExamQuestion(exam_id=exam.id, question_id=q.id, score=5))

    # Create another exam for course 3 (数据库原理)
    exam2 = Exam(name="数据库原理单元测试", course_id=courses[3].id, duration=20, total_score=40)
    db.add(exam2)
    db.flush()

    exam_questions2 = db.query(Question).filter(Question.course_id == courses[3].id).limit(8).all()
    for q in exam_questions2:
        db.add(ExamQuestion(exam_id=exam2.id, question_id=q.id, score=5))
