import os
from bs4 import BeautifulSoup
from pathlib import Path

def extract_questions_from_html(html_file):
    """从HTML文件中提取题目信息"""
    with open(html_file, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f.read(), 'html.parser')
    
    questions = []
    stats = {
        '单选题': 0,
        '多选题': 0,
        '填空题': 0,
        '判断题': 0,
        '简答题': 0
    }
    
    # 查找mark_table
    mark_table = soup.find('div', class_='mark_table')
    if not mark_table:
        return questions, stats
    
    # 获取所有mark_item
    mark_items = mark_table.find_all('div', class_='mark_item', recursive=False)
    
    question_types = ['单选题', '多选题', '填空题', '判断题', '简答题']
    
    for idx, mark_item in enumerate(mark_items):
        if idx >= len(question_types):
            break
            
        question_type = question_types[idx]
        
        # 查找所有题目详情
        question_details = mark_item.find_all('div', attrs={'aria-label': '题目详情'})
        
        for detail in question_details:
            # 提取题目
            mark_name = detail.find('h3', class_='mark_name')
            if not mark_name:
                continue
            
            question_text = mark_name.get_text(strip=True)
            
            options = []
            answer = ''
            
            # 根据题型提取选项和答案
            if question_type in ['单选题', '多选题', '判断题']:
                # 提取选项
                mark_letter = detail.find('ul', class_='mark_letter')
                if mark_letter:
                    option_items = mark_letter.find_all('li')
                    options = [item.get_text(strip=True) for item in option_items]
                
                # 提取答案
                mark_answer = detail.find('div', class_='mark_answer')
                if mark_answer:
                    answer_span = mark_answer.find('span', class_='colorGreen')
                    if answer_span:
                        answer = answer_span.get_text(strip=True)
            
            elif question_type in ['填空题', '简答题']:
                # 提取答案
                answer_dl = detail.find('dl', class_='colorGreen')
                if answer_dl:
                    answer = answer_dl.get_text(strip=True)
            
            # 记录题目
            questions.append({
                'type': question_type,
                'question': question_text,
                'options': options,
                'answer': answer
            })
            stats[question_type] += 1
    
    return questions, stats

def generate_markdown(all_questions, output_file):
    """生成Markdown文件"""
    with open(output_file, 'w', encoding='utf-8') as f:
        for q in all_questions:
            # 写入题型和题目
            f.write(f"#### ({q['type']}){q['question']}\n")
            
            # 写入选项
            if q['options']:
                for option in q['options']:
                    f.write(f"- {option}\n")
                f.write('\n')
            
            # 写入答案
            f.write(f"- **{q['answer']}**\n\n")

def main():
    """主函数"""
    html_folder = 'html'  # HTML文件所在文件夹
    output_file = 'questions.md'  # 输出的Markdown文件
    
    if not os.path.exists(html_folder):
        print(f"错误: 文件夹 '{html_folder}' 不存在")
        return
    
    # 获取所有HTML文件
    html_files = list(Path(html_folder).glob('*.html'))
    
    if not html_files:
        print(f"警告: 文件夹 '{html_folder}' 中没有找到HTML文件")
        return
    
    all_questions = []
    total_stats = {
        '单选题': 0,
        '多选题': 0,
        '填空题': 0,
        '判断题': 0,
        '简答题': 0
    }
    
    print("开始处理HTML文件...\n")
    
    for html_file in html_files:
        print(f"处理文件: {html_file.name}")
        questions, stats = extract_questions_from_html(html_file)
        all_questions.extend(questions)
        
        # 输出当前文件的统计信息
        file_total = sum(stats.values())
        print(f"  单选题: {stats['单选题']} 题")
        print(f"  多选题: {stats['多选题']} 题")
        print(f"  填空题: {stats['填空题']} 题")
        print(f"  判断题: {stats['判断题']} 题")
        print(f"  简答题: {stats['简答题']} 题")
        print(f"  文件总计: {file_total} 题\n")
        
        # 累加总统计
        for key in total_stats:
            total_stats[key] += stats[key]
    
    # 生成Markdown文件
    generate_markdown(all_questions, output_file)
    
    # 输出总统计信息
    grand_total = sum(total_stats.values())
    print("=" * 50)
    print("总体统计:")
    print(f"  单选题: {total_stats['单选题']} 题")
    print(f"  多选题: {total_stats['多选题']} 题")
    print(f"  填空题: {total_stats['填空题']} 题")
    print(f"  判断题: {total_stats['判断题']} 题")
    print(f"  简答题: {total_stats['简答题']} 题")
    print(f"  总计: {grand_total} 题")
    print(f"\nMarkdown文件已生成: {output_file}")

if __name__ == '__main__':
    main()
