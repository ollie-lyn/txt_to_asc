# -*- coding: utf-8 -*-
import streamlit as st
import re
from pathlib import Path
from typing import List, Tuple
import io
import base64

# 页面设置
st.set_page_config(
    page_title="TXT转ASC转换工具",
    page_icon="🔄",
    layout="wide"
)

# CSS样式
st.markdown("""
<style>
.stDownloadButton button {
    background-color: #4CAF50;
    color: white;
    border: none;
    padding: 8px 16px;
    text-align: center;
    text-decoration: none;
    display: inline-block;
    font-size: 16px;
    margin: 4px 2px;
    cursor: pointer;
    border-radius: 4px;
}
.stFileUploader {
    border: 2px dashed #ccc;
    border-radius: 5px;
    padding: 20px;
    text-align: center;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

# 转换函数
def is_numeric_pair(line: str) -> bool:
    """检查是否是有效的数字对"""
    return bool(re.match(r'^\s*[+-]?\d*\.?\d+\s+[+-]?\d*\.?\d+\s*$', line))

def parse_txt_numeric_lines(txt_content: str) -> List[str]:
    """解析文本中的数字对"""
    out = []
    for line in txt_content.splitlines():
        line = line.strip()
        if not line:
            continue
            
        # 提取所有数字
        numbers = re.findall(r'[-+]?\d*\.?\d+', line)
        if len(numbers) >= 2:
            try:
                # 格式化为制表符分隔
                out.append(f"{float(numbers[0]):.6f}\t{float(numbers[1]):.6f}")
            except ValueError:
                continue
                
    if not out:
        raise ValueError("未找到有效的数字对数据")
    return out

def convert_txt_to_asc(txt_content: str, template_content: str, invert_order: bool = True) -> str:
    """执行转换的核心函数"""
    # 处理模板
    tpl_lines = template_content.splitlines()
    numeric_lines = [i for i, line in enumerate(tpl_lines) if is_numeric_pair(line)]
    if not numeric_lines:
        raise ValueError("模板中未找到数字块")
    
    tpl_start, tpl_end = numeric_lines[0], numeric_lines[-1]
    
    # 处理数据
    data_lines = parse_txt_numeric_lines(txt_content)
    if invert_order:
        data_lines = list(reversed(data_lines))
    
    # 替换模板内容
    new_lines = tpl_lines[:tpl_start] + data_lines + tpl_lines[tpl_end+1:]
    return "\n".join(new_lines)

# 界面布局
st.title("📄 TXT转ASC文件转换工具")
st.markdown("""
将您的TXT数据文件转换为ASC格式，支持数据顺序反转。
""")

# 上传区域
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. 上传ASC模板文件")
    template_file = st.file_uploader("选择ASC模板文件", type=['asc'], key="template")

with col2:
    st.subheader("2. 上传TXT数据文件")
    txt_files = st.file_uploader("拖放TXT文件到这里", type=['txt'], accept_multiple_files=True, key="data")

# 参数设置
st.subheader("3. 转换参数")
invert_order = st.checkbox("反转数据顺序", value=True)
show_preview = st.checkbox("显示转换预览", value=True)

# 转换按钮
if st.button("开始转换", use_container_width=True):
    if not template_file:
        st.error("请先上传ASC模板文件")
    elif not txt_files:
        st.error("请上传至少一个TXT数据文件")
    else:
        try:
            # 读取模板
            template_content = template_file.getvalue().decode('utf-8')
            
            # 处理每个文件
            for txt_file in txt_files:
                with st.spinner(f"正在处理 {txt_file.name}..."):
                    try:
                        # 读取数据文件
                        txt_content = txt_file.getvalue().decode('utf-8')
                        
                        # 执行转换
                        asc_content = convert_txt_to_asc(txt_content, template_content, invert_order)
                        
                        # 显示预览
                        if show_preview:
                            with st.expander(f"预览 {txt_file.name} 转换结果"):
                                st.code(asc_content[:1000] + ("..." if len(asc_content) > 1000 else ""))
                        
                        # 提供下载
                        output_filename = f"{Path(txt_file.name).stem}.asc"
                        st.download_button(
                            label=f"下载 {output_filename}",
                            data=asc_content,
                            file_name=output_filename,
                            mime="text/plain",
                            key=f"dl_{txt_file.name}"
                        )
                        
                        st.success(f"{txt_file.name} 转换成功！")
                        
                    except Exception as e:
                        st.error(f"处理 {txt_file.name} 时出错: {str(e)}")
                        
        except Exception as e:
            st.error(f"转换过程中出错: {str(e)}")

# 使用说明
st.markdown("""
### 使用说明
1. **上传ASC模板文件** - 选择包含格式的.asc文件作为模板
2. **上传TXT数据文件** - 可以拖放一个或多个.txt文件
3. **设置转换参数** - 选择是否需要反转数据顺序
4. **开始转换** - 点击按钮执行转换
5. **下载结果** - 转换完成后可下载生成的.asc文件

### 注意事项
- 确保TXT文件包含两列数字数据
- 模板文件中需要包含一个数字块作为替换目标
- 支持批量转换多个TXT文件
""")

# 示例文件下载
st.markdown("""
### 示例文件下载
需要测试工具？下载我们的示例文件：
""")

col1, col2 = st.columns(2)
with col1:
    st.download_button(
        label="下载示例模板文件",
        data="""Header information
1.0\t2.0
2.0\t3.0
3.0\t4.0
Footer information""",
        file_name="template.asc",
        mime="text/plain"
    )

with col2:
    st.download_button(
        label="下载示例数据文件",
        data="""10.0\t20.0
20.0\t30.0
30.0\t40.0""",
        file_name="data.txt",
        mime="text/plain"
    )