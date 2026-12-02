CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    title TEXT,
    source_type TEXT
);

CREATE TABLE chunks (
    id INTEGER PRIMARY KEY,
    doc_id INTEGER,
    content TEXT,
    token_count INTEGER
);

INSERT INTO documents VALUES (1, '机器学习笔记', 'pdf');
INSERT INTO documents VALUES (2, 'Python教程', 'md');
INSERT INTO documents VALUES (3, '深度学习讲义', 'pdf');

INSERT INTO chunks VALUES (1, 1, '监督学习概述', 120);
INSERT INTO chunks VALUES (2, 1, '决策树原理', 200);
INSERT INTO chunks VALUES (3, 2, '列表与字典', 80);
INSERT INTO chunks VALUES (4, 3, '神经网络基础', 150);
INSERT INTO chunks VALUES (5, 3, '反向传播', 180);
