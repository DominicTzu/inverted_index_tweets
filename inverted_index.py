import csv
import re
from collections import defaultdict

class Posting:
    """一个Posting节点，包含文档id和指向下一个Posting的指针"""
    def __init__(self, doc_id, next_posting=None):
        self.doc_id = doc_id
        self.next = next_posting

class InvertedIndex:
    """非位置倒排索引（non-positional inverted index）"""
    def __init__(self):
        # 词典: term -> (postings_size, pointer_to_postings)
        self.dictionary = {} # dictionary存的是 term -> {'size': int, 'pointer': term_id}，其中term_id用于在postings_storage中查找对应的Posting链表
        # postings存储: term_id -> Posting链表的起点，即表头
        self.postings_storage = {} # dictionary相当于目录，postings_storage相当于实际存储数据的地方
        self.term_id_counter = 0

    # def normalize(self, text):
    #     """分词与归一化"""
    #     text = text.lower()
    #     tokens = re.findall(r'\b\w+\b', text)  # 仅保留字母数字
    #     return tokens

    def index(self, filename):
        """构建倒排索引"""
        with open(filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f) # streaming CSV rows as dictionaries
            for row in reader:
                doc_id = row['id'] # id as document identifier
                text = row['clean_text']
                terms = set(text.split())  # set to avoid duplicate terms in the same document

                for term in terms:
                    if term not in self.dictionary:
                        # 为新term分配一个term_id并创建新的posting链表
                        term_id = self.term_id_counter # new id for the new term
                        self.term_id_counter += 1
                        posting = Posting(doc_id) # new term does not have next posting
                        self.postings_storage[term_id] = posting
                        self.dictionary[term] = {
                            'size': 1,
                            'pointer': term_id # pointer to the posting list head
                        }
                    else:
                        # 将新posting插入链表头部，头插法
                        term_id = self.dictionary[term]['pointer'] # get the exact id for the existing term
                        head = self.postings_storage[term_id] # current head of the posting list
                        new_posting = Posting(doc_id, head) # new posting points to the current head
                        self.postings_storage[term_id] = new_posting # update head to new posting
                        self.dictionary[term]['size'] += 1

    def get_postings_list(self, term):
        """返回一个term对应的所有doc_id列表"""
        #term = term.lower()
        if term not in self.dictionary:
            return []
        term_id = self.dictionary[term]['pointer']
        postings = []
        node = self.postings_storage[term_id]
        while node:
            postings.append(node.doc_id)
            node = node.next
        return sorted(postings) # return sorted list of doc_ids for consistent order

    def query_single(self, term):
        """查询单个term"""
        return self.get_postings_list(term)

    def query_and(self, term1, term2):
        """两个term的AND查询（使用迭代器交集算法）"""
        p1 = iter(self.get_postings_list(term1))
        p2 = iter(self.get_postings_list(term2))
        result = []

        try:
            doc1 = next(p1)
            doc2 = next(p2)
            while True:
                if doc1 == doc2:
                    result.append(doc1)
                    doc1 = next(p1)
                    doc2 = next(p2)
                elif doc1 < doc2:
                    doc1 = next(p1)
                else:
                    doc2 = next(p2)
        except StopIteration: # one of the postings lists is exhausted
            pass
        return result
    

index = InvertedIndex()
index.index("cleaned_tweets.csv")

# 查询单词
print(index.query_single("malaria")[:10])
print("#"*20)
# 查询AND组合
print(index.query_and("malaria", "vaccine")[:10])
print("#"*20)
# 复合查询
results = index.query_and("malaria", "vaccine")
results = set(index.query_and("malaria", "vaccine"))
results &= set(index.query_and("side", "effects"))
print(list(results)[:10])