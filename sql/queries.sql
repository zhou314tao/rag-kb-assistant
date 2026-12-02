SELECT documents.title, COUNT(*)
FROM chunks
JOIN documents ON chunks.doc_id = documents.id
GROUP BY documents.title;
