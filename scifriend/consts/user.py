from enum import StrEnum


class UserRoleEnum(StrEnum):
    """
    用户的角色枚举
    """
    STUDENT = "stu"  # 学生
    TEACHER = "tec"  # 教师
    PARENT = "pat"   # 家长
    ADMIN = "admin"  # 管理员
