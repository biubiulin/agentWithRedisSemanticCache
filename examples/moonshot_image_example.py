"""
使用示例: Moonshot API (Kimi k2.5) 文件分析 (支持图片和PDF)
"""

from app.provider import analyze_file_with_moonshot


def main():
    """
    主函数示例：使用Moonshot API分析图片或PDF文件

    配置要求:
    1. 在.env文件中设置以下环境变量:
       MOONSHOT_API_KEY=your_moonshot_api_key
       MOONSHOT_BASE_URL=https://api.moonshot.cn/v1 (可选，默认)
       MOONSHOT_MODEL=kimi-k2.5 (可选，默认)

    2. 确保已安装openai库:
       pip install openai
    """

    # ========== 图片分析示例 ==========
    image_path = "C:/Users/liangxl/Downloads/pic1.jpg"

    # 示例1: 基本图片分析
    result1 = analyze_file_with_moonshot(image_path)
    print("基本图片分析:", result1)

    # 示例2: 指定提示词（OCR文字识别）
    result2 = analyze_file_with_moonshot(image_path, prompt="请识别图片中的文字内容")
    print("文字识别结果:", result2)

    # 示例3: 复杂场景分析
    result3 = analyze_file_with_moonshot(
        image_path, prompt="这张图片展示的是什么场景？有什么细节值得关注？"
    )
    print("场景分析结果:", result3)

    # ========== PDF分析示例 ==========
    pdf_path = "C:/Users/liangxl/Downloads/liangxialin_ai.pdf"

    # 示例4: PDF内容总结
    result4 = analyze_file_with_moonshot(pdf_path, prompt="请总结这份PDF的主要内容")
    print("PDF总结:", result4)

    # 示例5: PDF文字提取
    result5 = analyze_file_with_moonshot(
        pdf_path, prompt="请提取这份PDF中的所有文字内容"
    )
    print("PDF文字提取:", result5)


if __name__ == "__main__":
    main()
