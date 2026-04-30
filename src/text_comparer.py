import re
from typing import List, Tuple, Dict, Any
from enum import Enum


class ChangeType(Enum):
    UNCHANGED = "unchanged"
    INSERTED = "inserted"
    DELETED = "deleted"
    MODIFIED = "modified"


class TextComparer:
    def __init__(self):
        try:
            from diff_match_patch import diff_match_patch
            self.dmp = diff_match_patch()
        except ImportError:
            raise ImportError("diff-match-patch not installed. Run: pip install diff-match-patch")
    
    def _clean_text_for_comparison(self, text: str) -> str:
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
        
        diffs = self.dmp.diff_main(clean1, clean2)
        self.dmp.diff_cleanupSemantic(diffs)
        
        total_chars = sum(len(text) for op, text in diffs)
        if total_chars == 0:
            return 0.0
        
        same_chars = sum(len(text) for op, text in diffs if op == 0)
        return same_chars / total_chars
    
    def _get_character_diff(self, old_text: str, new_text: str) -> List[Tuple[int, str]]:
        diffs = self.dmp.diff_main(old_text, new_text)
        self.dmp.diff_cleanupSemantic(diffs)
        return diffs
    
    def compare_paragraphs(
        self, 
        old_paragraphs: List[Tuple[str, str]], 
        new_paragraphs: List[Tuple[str, str]]
    ) -> List[Dict[str, Any]]:
        results = []
        
        old_dict = {pid: text for pid, text in old_paragraphs}
        new_dict = {pid: text for pid, text in new_paragraphs}
        
        old_pids = [pid for pid, _ in old_paragraphs]
        new_pids = [pid for pid, _ in new_paragraphs]
        
        all_pids = set(old_pids + new_pids)
        
        matched_pairs = []
        old_unmatched = set(old_pids)
        new_unmatched = set(new_pids)
        
        for old_pid in old_pids:
            if old_pid not in old_unmatched:
                continue
            old_text = old_dict[old_pid]
            
            best_match = None
            best_similarity = 0.8
            
            for new_pid in new_unmatched:
                new_text = new_dict[new_pid]
                similarity = self._compute_similarity(old_text, new_text)
                
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match = new_pid
            
            if best_match:
                matched_pairs.append((old_pid, best_match))
                old_unmatched.remove(old_pid)
                new_unmatched.remove(best_match)
        
        for old_pid, new_pid in matched_pairs:
            old_text = old_dict[old_pid]
            new_text = new_dict[new_pid]
            
            similarity = self._compute_similarity(old_text, new_text)
            
            if similarity == 1.0:
                results.append({
                    'type': ChangeType.UNCHANGED,
                    'old_id': old_pid,
                    'new_id': new_pid,
                    'old_text': old_text,
                    'new_text': new_text,
                    'similarity': 1.0,
                    'char_diffs': self._get_character_diff(old_text, new_text)
                })
            else:
                results.append({
                    'type': ChangeType.MODIFIED,
                    'old_id': old_pid,
                    'new_id': new_pid,
                    'old_text': old_text,
                    'new_text': new_text,
                    'similarity': similarity,
                    'char_diffs': self._get_character_diff(old_text, new_text)
                })
        
        for old_pid in old_unmatched:
            results.append({
                'type': ChangeType.DELETED,
                'old_id': old_pid,
                'new_id': None,
                'old_text': old_dict[old_pid],
                'new_text': None,
                'similarity': 0.0,
                'char_diffs': None
            })
        
        for new_pid in new_unmatched:
            results.append({
                'type': ChangeType.INSERTED,
                'old_id': None,
                'new_id': new_pid,
                'old_text': None,
                'new_text': new_dict[new_pid],
                'similarity': 0.0,
                'char_diffs': None
            })
        
        return sorted(results, key=lambda x: (x['old_id'] or x['new_id'] or 'z'))
    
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
