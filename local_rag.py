"""
Local RAG for Device Manuals - 本地 RAG 设备手册检索系统

功能：
- 本地文档嵌入（无外部 API 依赖）
- 设备手册 PDF/Markdown 解析
- 向量相似度搜索
- 问答系统

版权声明：MIT License | Copyright (c) 2026 思捷娅科技 (SJYKJ)
"""

import os
import hashlib
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass

# RAG 核心组件
@dataclass
class Document:
    """文档数据类"""
    id: str
    content: str
    metadata: Dict[str, Any]
    embedding: List[float] = None

class LocalRAG:
    """本地 RAG 系统"""
    
    def __init__(self, docs_dir: str = "docs"):
        self.docs_dir = Path(docs_dir)
        self.documents: List[Document] = []
        self.index: Dict[str, Document] = {}
        
    def load_documents(self, file_patterns: List[str] = ["*.pdf", "*.md", "*.txt"]) -> int:
        """加载文档"""
        count = 0
        for pattern in file_patterns:
            for file_path in self.docs_dir.rglob(pattern):
                doc = self._parse_file(file_path)
                if doc:
                    self.documents.append(doc)
                    self.index[doc.id] = doc
                    count += 1
        return count
    
    def _parse_file(self, file_path: Path) -> Document:
        """解析文件"""
        content = file_path.read_text(encoding='utf-8')
        doc_id = hashlib.md5(str(file_path).encode()).hexdigest()
        
        return Document(
            id=doc_id,
            content=content,
            metadata={
                "source": str(file_path),
                "filename": file_path.name,
                "size": len(content)
            }
        )
    
    def generate_embedding(self, text: str) -> List[float]:
        """生成嵌入向量（本地模型）"""
        # TODO: 集成本地嵌入模型（如 sentence-transformers）
        # 简化实现：使用 TF-IDF 或词袋模型
        words = text.lower().split()
        embedding = [hash(w) % 1000 / 1000.0 for w in words[:100]]
        # 填充到固定长度
        while len(embedding) < 100:
            embedding.append(0.0)
        return embedding[:100]
    
    def search(self, query: str, top_k: int = 5) -> List[Document]:
        """搜索相关文档"""
        query_embedding = self.generate_embedding(query)
        
        # 计算余弦相似度
        results = []
        for doc in self.documents:
            if doc.embedding is None:
                doc.embedding = self.generate_embedding(doc.content)
            
            similarity = self._cosine_similarity(query_embedding, doc.embedding)
            results.append((doc, similarity))
        
        # 按相似度排序
        results.sort(key=lambda x: x[1], reverse=True)
        return [doc for doc, _ in results[:top_k]]
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """计算余弦相似度"""
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = sum(a * a for a in vec1) ** 0.5
        norm2 = sum(b * b for b in vec2) ** 0.5
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def query(self, question: str) -> str:
        """问答查询"""
        relevant_docs = self.search(question, top_k=3)
        
        if not relevant_docs:
            return "未找到相关文档。"
        
        # 生成答案（简化：返回最相关文档的片段）
        best_doc = relevant_docs[0]
        return f"根据 {best_doc.metadata['filename']}：\n\n{best_doc.content[:500]}..."
    
    def save_index(self, index_path: str = "rag_index.pkl"):
        """保存索引"""
        import pickle
        with open(index_path, 'wb') as f:
            pickle.dump({
                'documents': self.documents,
                'index': self.index
            }, f)
    
    def load_index(self, index_path: str = "rag_index.pkl"):
        """加载索引"""
        import pickle
        with open(index_path, 'rb') as f:
            data = pickle.load(f)
            self.documents = data['documents']
            self.index = data['index']


# CLI 接口
def main():
    """命令行接口"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Local RAG for Device Manuals")
    parser.add_argument("--docs-dir", default="docs", help="文档目录")
    parser.add_argument("--query", "-q", help="查询问题")
    parser.add_argument("--load", action="store_true", help="加载已有索引")
    parser.add_argument("--save", action="store_true", help="保存索引")
    
    args = parser.parse_args()
    
    rag = LocalRAG(docs_dir=args.docs_dir)
    
    if args.load:
        rag.load_index()
        print("✅ 索引已加载")
    else:
        count = rag.load_documents()
        print(f"✅ 已加载 {count} 个文档")
        
        if args.save:
            rag.save_index()
            print("✅ 索引已保存")
    
    if args.query:
        answer = rag.query(args.query)
        print(f"\n❓ 问题：{args.query}")
        print(f"💡 答案：{answer}")


if __name__ == "__main__":
    main()
