from enum import IntEnum


class SciArticleParseProcess(IntEnum):
    """
    sci article 的解析过程标识
    这些标识会在 database 以 int 形式作为记录
    """
    NOT_PARSED = 0          # 未解析    
    DOWNLOADED = 1          # 下载完成
    LAYOUT_ANALYZED = 2     # 布局分析完成
    CONTENT_GENERATED = 3   # 内容生成完成


class LearnDoLevel(IntEnum):
    """
    Learn do 的面向用户的群体类型
    """
    ELEMENTARY = 1
    MIDDLE = 2
    HIGH = 3
