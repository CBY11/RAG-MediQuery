import argparse
import logging
import os
import time

import embedding
import chromaDB
import llm_api
import prompt_work
import gradio as gr
import gen_hyde, gen_rewrite, gen_stepback

os.environ['LOG_LEVEL'] = 'INFO'  # 设置环境变量

# 获取环境变量中的日志级别，默认使用 'INFO'
log_level = os.getenv('LOG_LEVEL', 'INFO').upper()

# 设置日志配置
logging.basicConfig(level=log_level)


def parse_args():
    # 创建 ArgumentParser 对象
    parser = argparse.ArgumentParser(description="命令行参数示例，包括默认值")

    # # 添加命令行参数
    # parser.add_argument('-c', '--csv_file_path', type=str, help="CSV 文件路径",
    #                     default='./DataPreprocessing/small.csv')  # 默认值
    # parser.add_argument('-e', '--encoding', type=str, help="文件编码", default='GB2312')  # 默认值
    parser.add_argument('-d', '--db_path', type=str, help="数据库路径", default='./chromaDB_all_std')  # 默认值
    parser.add_argument('-n', '--collection_name', type=str, help="集合名称", default='pediatric-1')  # 默认值
    # 启用hyde
    parser.add_argument('-hyde', '--enable_hyde', action='store_true', help="启用HyDE功能", default=True)
    # 启用rewrite
    parser.add_argument('-rewrite', '--enable_rewrite', action='store_true', help="启用Rewrite功能", default=True)
    # 启用stepback
    parser.add_argument('-stepback', '--enable_stepback', action='store_true', help="启用StepBack功能", default=True)
    parser.add_argument('--n_results', type=int, help="返回查询结果的数量", default=10)  # 默认值
    parser.add_argument('--rebuild_db', type=bool, help="是否重新构建数据库", default=False)  # 默认值

    return parser.parse_args()


def main():
    # 解析命令行参数
    args = parse_args()

    # 打印解析后的配置
    # logging.info(f"CSV 文件路径: {args.csv_file_path}")
    # logging.info(f"编码: {args.encoding}")
    logging.info(f"数据库路径: {args.db_path}")
    logging.info(f"集合名称: {args.collection_name}")
    logging.info(f"返回查询结果的数量: {args.n_results}")
    logging.info(f"是否重新构建数据库: {args.rebuild_db}")
    logging.info(f"启用HyDE功能: {args.enable_hyde}")
    logging.info(f"启用Rewrite功能: {args.enable_rewrite}")
    logging.info(f"启用StepBack功能: {args.enable_stepback}")

    if args.rebuild_db:
        # 重建数据库
        embeddings, documents = embedding.run(args.csv_file_path, args.encoding)
        collection = chromaDB.run(path=args.db_path,
                                  collection_name=args.collection_name,
                                  documents=documents,
                                  embeddings=embeddings)
    else:
        # 加载数据库集合
        collection = chromaDB.test_getdb(path=args.db_path, collection_name=args.collection_name)

    standardizer = prompt_work.QueryStandardizer()



    def echo(qs, history):
        history.append((qs, ""))  # 历史记录中加入用户输入的问题
        context = "\n".join([f"用户: {msg}\n助手: {resp}" for msg, resp in history])
        query_type = prompt_work.judge_question_type(qs)
        logging.info(f"问题类型: {query_type}")
        if query_type == "good":
            standardized_qs = standardizer.standardize_query(qs)
            logging.info(f"标准化后的问题: {standardized_qs}")
            # 获取查询内容的嵌入向量
            qs_embedding = embedding.ollama_embedding_by_api(standardized_qs)
            # 查询数据库
            res = collection.query(query_embeddings=[qs_embedding, ], query_texts=qs, n_results=args.n_results)
            if args.enable_hyde:
                res = gen_hyde.gen_hyde(res, args)
            if args.enable_rewrite:
                res = gen_rewrite.gen_rewrite(res, args)

            # 合并查询结果
            final_output = ""
            logging.info("查询结果：")
            for i in range(args.n_results):
                try:
                    result = res["documents"][0][i + 1]  # 获取第i个结果
                    final_output += result + "\n"
                    logging.info(f"结果 {i + 1}:")
                    logging.info('\n'.join(result.split()))
                    logging.info(
                        "============================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================================")
                except IndexError:
                    logging.info(f"结果 {i + 1}: 无结果")

            final_query = f"""
            这里是上下文：{context}\n\n
            这是你要回答的问题{qs}.
            请使用提供的数据信息进行回答:'{final_output}'.
            不要胡编乱造，涉及的敏感词请替换成同义词。可以润色内容，
            使其贴切或易懂,只回答提的问题，可以结合用户和助手的对话内容。
            """
        else:
            final_query = f"""
            这里是上下文：{context}\n\n
            这是你要回答的问题{qs}.
            不要瞎编，涉及的敏感词请替换成同义词。可以润色内容，
            使其贴切或易懂,只回答提的问题，可以结合用户和助手的对话内容。
            """
        logging.info(f"最终查询: {final_query}")
        opening_statement = "小助手正在借助数据库思考，请稍后..."
        for i in range(len(opening_statement)):
            time.sleep(0.01)
            yield opening_statement[:i + 1]  # 逐步返回小助手的思考过程
        final_answer = llm_api.dp_generate_by_webapi(final_query)
        logging.info(f"最终回答: {final_answer}")

        # Add a newline for separation
        yield "\n"

        # Yield final answer word-by-word
        for i in range(len(final_answer)):
            time.sleep(0.03)  # Adjust the delay as needed
            yield final_answer[:i + 1]
        history[-1] = (qs, final_answer.strip())

        return final_answer

    def echo_commondp(qs, history):
        history.append((qs, ""))  # 历史记录中加入用户输入的问题
        context = "\n".join([f"用户: {msg}\n助手: {resp}" for msg, resp in history])
        final_query = f"""
        这里是上下文：{context}\n\n
        这是你要回答的问题{qs}.
        不要瞎编，涉及的敏感词请替换成同义词。可以润色内容，
        使其贴切或易懂,只回答我提的问题，问题没问的哪怕给了信息，也不用回答,可以结合用户和助手的对话内容。
        """
        logging.info(f"最终查询: {final_query}")
        opening_statement = "小助手正在借助通用大模型deepseek思考，请稍后..."
        for i in range(len(opening_statement)):
            time.sleep(0.01)
            yield opening_statement[:i + 1]  # 逐步返回小助手的思考过程
        final_answer = llm_api.dp_generate_by_webapi(final_query)
        logging.info(f"最终回答: {final_answer}")

        # Add a newline for separation
        yield "\n"

        # Yield final answer word-by-word
        for i in range(len(final_answer)):
            time.sleep(0.03)  # Adjust the delay as needed
            yield final_answer[:i + 1]
        history[-1] = (qs, final_answer.strip())

        return final_answer

    # 启动 Gradio 界面
    with gr.Blocks() as demo:  # web页面效果主代码

        with gr.Tab("deepseek + RAG"):  # 问答页面
            # 创建 Chatbot 实例并设置高度
            chatbot = gr.Chatbot(height=600)  # 设置高度为600像素
            qa_interface = gr.ChatInterface(
                fn=echo,
                chatbot=chatbot  # 将自定义的 Chatbot 传递给 ChatInterface
            )

        with gr.Tab("普通deepseek"):
            # 创建 Chatbot 实例并设置高度
            chatbot = gr.Chatbot(height=600)  # 设置高度为600像素
            qa_interface = gr.ChatInterface(
                fn=echo_commondp,
                chatbot=chatbot  # 将自定义的 Chatbot 传递给 ChatInterface
            )
    demo.launch()  # 启动 Gradio 界面


if __name__ == '__main__':
    main()
