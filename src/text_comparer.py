import re
from typing import List, Tuple, Dict, Any, Optional
from enum import Enum
from dataclasses import dataclass


class ChangeType(Enum):
    UNCHANGED = "unchanged"
    INSERTED = "inserted"
    DELETED = "deleted"
    MODIFIED = "modified"


@dataclass
class AlignmentCell:
    score: float
    backtrack: str
    old_idx: int
    new_idx: int


@dataclass
class ParagraphInfo:
    pid: str
    text: str
    clean_text: str
    index: int


class TextComparer:
    def __init__(self):
        try:
            from diff_match_patch import diff_match_patch
            self.dmp = diff_match_patch()
        except ImportError:
            raise ImportError("diff-match-patch not installed. Run: pip install diff-match-patch")
        
        self.match_threshold = 0.6
        self.gap_penalty = -0.3
        self.exact_match_bonus = 1.5
    
    def _clean_text_for_comparison(self, text: str) -> str:
        if not text:
            return ""
        pattern = r'[，。、；：""\'\'（）【】《》！？,.\s]+'
        text = re.sub(pattern, ' ', text)
        return text.strip()
    
    def _compute_similarity(self, text1: str, text2: str) -> float:
        clean1 = self._clean_text_for_comparison(text1)
        clean2 = self._clean_text_for_comparison(text2)
        
        if not clean1 and not clean2:
            return 1.0
        if not clean1 or not clean2:
            return 0.0
        
        if clean1 == clean2:
            return 1.0
        
        diffs = self.dmp.diff_main(clean1, clean2)
        self.dmp.diff_cleanupSemantic(diffs)
        
        total_chars = sum(len(text) for op, text in diffs)
        if total_chars == 0:
            return 0.0
        
        same_chars = sum(len(text) for op, text in diffs if op == 0)
        return same_chars / total_chars
    
    def _get_character_diff(self, old_text: str, new_text: str) -> List[Tuple[int, str]]:
        if not old_text and not new_text:
            return []
        if old_text == new_text:
            return [(0, old_text)]
        
        diffs = self.dmp.diff_main(old_text or "", new_text or "")
        self.dmp.diff_cleanupSemantic(diffs)
        return diffs
    
    def _build_paragraph_info(self, paragraphs: List[Tuple[str, str]]) -> List[ParagraphInfo]:
        result = []
        for idx, (pid, text) in enumerate(paragraphs):
            clean_text = self._clean_text_for_comparison(text)
            result.append(ParagraphInfo(
                pid=pid,
                text=text,
                clean_text=clean_text,
                index=idx
            ))
        return result
    
    def _build_similarity_matrix(
        self,
        old_paragraphs: List[ParagraphInfo],
        new_paragraphs: List[ParagraphInfo]
    ) -> List[List[float]]:
        m = len(old_paragraphs)
        n = len(new_paragraphs)
        
        matrix = [[0.0 for _ in range(n)] for _ in range(m)]
        
        for i in range(m):
            for j in range(n):
                similarity = self._compute_similarity(
                    old_paragraphs[i].text,
                    new_paragraphs[j].text
                )
                matrix[i][j] = similarity
        
        return matrix
    
    def _needleman_wunsch_align(
        self,
        old_paragraphs: List[ParagraphInfo],
        new_paragraphs: List[ParagraphInfo],
        similarity_matrix: List[List[float]]
    ) -> List[Tuple[Optional[int], Optional[int]]]:
        m = len(old_paragraphs)
        n = len(new_paragraphs)
        
        dp = [[0.0 for _ in range(n + 1)] for _ in range(m + 1)]
        backtrack = [["" for _ in range(n + 1)] for _ in range(m + 1)]
        
        for i in range(1, m + 1):
            dp[i][0] = dp[i - 1][0] + self.gap_penalty
            backtrack[i][0] = "up"
        
        for j in range(1, n + 1):
            dp[0][j] = dp[0][j - 1] + self.gap_penalty
            backtrack[0][j] = "left"
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                similarity = similarity_matrix[i - 1][j - 1]
                
                if similarity > self.match_threshold:
                    if similarity == 1.0:
                        match_score = similarity * self.exact_match_bonus
                    else:
                        match_score = similarity
                else:
                    match_score = -float('inf')
                
                delete_score = dp[i - 1][j] + self.gap_penalty
                insert_score = dp[i][j - 1] + self.gap_penalty
                
                scores = {
                    "diag": match_score,
                    "up": delete_score,
                    "left": insert_score
                }
                
                max_score = max(scores.values())
                max_key = max(scores, key=lambda k: scores[k])
                
                dp[i][j] = max_score
                backtrack[i][j] = max_key
        
        alignment = []
        i, j = m, n
        
        while i > 0 or j > 0:
            move = backtrack[i][j]
            
            if move == "diag":
                old_idx = i - 1 if i > 0 else None
                new_idx = j - 1 if j > 0 else None
                
                if old_idx is not None and new_idx is not None:
                    similarity = similarity_matrix[old_idx][new_idx]
                    if similarity > self.match_threshold:
                        alignment.append((old_idx, new_idx))
                    else:
                        alignment.append((old_idx, None))
                        alignment.append((None, new_idx))
                i -= 1
                j -= 1
            elif move == "up":
                alignment.append((i - 1, None))
                i -= 1
            elif move == "left":
                alignment.append((None, j - 1))
                j -= 1
        
        alignment.reverse()
        return alignment
    
    def _find_best_matches(
        self,
        old_paragraphs: List[ParagraphInfo],
        new_paragraphs: List[ParagraphInfo],
        similarity_matrix: List[List[float]]
    ) -> List[Tuple[Optional[int], Optional[int]]]:
        m = len(old_paragraphs)
        n = len(new_paragraphs)
        
        if m == 0 and n == 0:
            return []
        if m == 0:
            return [(None, j) for j in range(n)]
        if n == 0:
            return [(i, None) for i in range(m)]
        
        return self._needleman_wunsch_align(old_paragraphs, new_paragraphs, similarity_matrix)
    
    def compare_paragraphs(
        self, 
        old_paragraphs: List[Tuple[str, str]], 
        new_paragraphs: List[Tuple[str, str]]
    ) -> List[Dict[str, Any]]:
        old_info = self._build_paragraph_info(old_paragraphs)
        new_info = self._build_paragraph_info(new_paragraphs)
        
        if not old_info and not new_info:
            return []
        
        if old_info and new_info:
            similarity_matrix = self._build_similarity_matrix(old_info, new_info)
            alignment = self._find_best_matches(old_info, new_info, similarity_matrix)
        elif old_info:
            alignment = [(i, None) for i in range(len(old_info))]
        else:
            alignment = [(None, j) for j in range(len(new_info))]
        
        results = []
        aligned_old = set()
        aligned_new = set()
        
        for old_idx, new_idx in alignment:
            if old_idx is not None and new_idx is not None:
                aligned_old.add(old_idx)
                aligned_new.add(new_idx)
                
                old_p = old_info[old_idx]
                new_p = new_info[new_idx]
                
                similarity = self._compute_similarity(old_p.text, new_p.text)
                
                if similarity == 1.0:
                    results.append({
                        'type': ChangeType.UNCHANGED,
                        'old_id': old_p.pid,
                        'new_id': new_p.pid,
                        'old_text': old_p.text,
                        'new_text': new_p.text,
                        'similarity': 1.0,
                        'char_diffs': self._get_character_diff(old_p.text, new_p.text),
                        'old_index': old_p.index,
                        'new_index': new_p.index
                    })
                else:
                    results.append({
                        'type': ChangeType.MODIFIED,
                        'old_id': old_p.pid,
                        'new_id': new_p.pid,
                        'old_text': old_p.text,
                        'new_text': new_p.text,
                        'similarity': similarity,
                        'char_diffs': self._get_character_diff(old_p.text, new_p.text),
                        'old_index': old_p.index,
                        'new_index': new_p.index
                    })
            
            elif old_idx is not None:
                old_p = old_info[old_idx]
                results.append({
                    'type': ChangeType.DELETED,
                    'old_id': old_p.pid,
                    'new_id': None,
                    'old_text': old_p.text,
                    'new_text': None,
                    'similarity': 0.0,
                    'char_diffs': None,
                    'old_index': old_p.index,
                    'new_index': None
                })
            
            elif new_idx is not None:
                new_p = new_info[new_idx]
                results.append({
                    'type': ChangeType.INSERTED,
                    'old_id': None,
                    'new_id': new_p.pid,
                    'old_text': None,
                    'new_text': new_p.text,
                    'similarity': 0.0,
                    'char_diffs': None,
                    'old_index': None,
                    'new_index': new_p.index
                })
        
        for old_idx in range(len(old_info)):
            if old_idx not in aligned_old:
                old_p = old_info[old_idx]
                results.append({
                    'type': ChangeType.DELETED,
                    'old_id': old_p.pid,
                    'new_id': None,
                    'old_text': old_p.text,
                    'new_text': None,
                    'similarity': 0.0,
                    'char_diffs': None,
                    'old_index': old_p.index,
                    'new_index': None
                })
        
        for new_idx in range(len(new_info)):
            if new_idx not in aligned_new:
                new_p = new_info[new_idx]
                results.append({
                    'type': ChangeType.INSERTED,
                    'old_id': None,
                    'new_id': new_p.pid,
                    'old_text': None,
                    'new_text': new_p.text,
                    'similarity': 0.0,
                    'char_diffs': None,
                    'old_index': None,
                    'new_index': new_p.index
                })
        
        def sort_key(result):
            old_idx = result.get('old_index')
            new_idx = result.get('new_index')
            
            if old_idx is not None and new_idx is not None:
                return (old_idx, 'm')
            elif old_idx is not None:
                return (old_idx, 'd')
            elif new_idx is not None:
                return (new_idx, 'i')
            else:
                return (float('inf'), 'z')
        
        results.sort(key=sort_key)
        return results
    
    def get_change_statistics(self, comparison_results: List[Dict[str, Any]]) -> Dict[str, int]:
        stats = {
            'unchanged': 0,
            'inserted': 0,
            'deleted': 0,
            'modified': 0,
            'total': len(comparison_results)
        }
        
        for result in comparison_results:
            change_type = result['type']
            if change_type == ChangeType.UNCHANGED:
                stats['unchanged'] += 1
            elif change_type == ChangeType.INSERTED:
                stats['inserted'] += 1
            elif change_type == ChangeType.DELETED:
                stats['deleted'] += 1
            elif change_type == ChangeType.MODIFIED:
                stats['modified'] += 1
        
        return stats
    
    def extract_changes_from_paragraph(
        self,
        old_text: str,
        new_text: str,
        char_diffs: List[Tuple[int, str]]
    ) -> List[Dict[str, Any]]:
        if not char_diffs:
            return []
        
        changes = []
        current_deleted = []
        current_inserted = []
        
        for op, text in char_diffs:
            if op == -1:
                current_deleted.append(text)
            elif op == 1:
                current_inserted.append(text)
            else:
                if current_deleted or current_inserted:
                    change = {
                        'old_text': ''.join(current_deleted) if current_deleted else None,
                        'new_text': ''.join(current_inserted) if current_inserted else None,
                        'change_type': 'modified' if current_deleted and current_inserted else 
                                       ('deleted' if current_deleted else 'inserted')
                    }
                    changes.append(change)
                    current_deleted = []
                    current_inserted = []
        
        if current_deleted or current_inserted:
            change = {
                'old_text': ''.join(current_deleted) if current_deleted else None,
                'new_text': ''.join(current_inserted) if current_inserted else None,
                'change_type': 'modified' if current_deleted and current_inserted else 
                               ('deleted' if current_deleted else 'inserted')
            }
            changes.append(change)
        
        return changes
