import re

class TextCleaner:
    """
    Cleans raw text extracted from PDFs.
    Removes headers, footers, page numbers, and fixes hyphenation.
    """
    
    def __init__(self):
        # F8: Improved Page Number Regex (e.g. "Trang 1/10", "Page 5 of 20")
        self.page_number_pattern = re.compile(
            r'^\s*(-?\s*\d+\s*-?|page\s*\d+(\s*of\s*\d+)?|trang\s*\d+(\/\d+)?)\s*$', 
            re.IGNORECASE | re.MULTILINE
        )
        
        # Pattern for multiple newlines
        self.multiple_newlines_pattern = re.compile(r'\n\s*\n')
        
        # Pattern for hyphenated words at end of line (e.g. "com-\nputer") -> "computer"
        # Vietnamese might not use this much compared to English, but safe to have.
        # self.hyphenation_pattern = re.compile(r'([a-zđàáâãèéêìíòóôõùúýăưĩfv])-\n([a-zđàáâãèéêìíòóôõùúýăưĩfv])', re.IGNORECASE)

    def clean_text(self, text: str) -> str:
        """
        Main cleaning function.
        """
        if not text:
            return ""

        # 1. Remove Page Numbers
        cleaned = self.page_number_pattern.sub('', text)
        
        # 2. Fix hyphenation (Optional/Careful with this)
        # cleaned = self.hyphenation_pattern.sub(r'\1\2', cleaned)
        
        # 3. Collapse multiple newlines to double newline (Paragraph break)
        # and single newlines to spaces (flow text) - This is tricky. 
        # For now, let's just trim whitespace line by line.
        
        lines = [line.strip() for line in cleaned.split('\n')]
        
        # Filter empty lines
        non_empty_lines = [line for line in lines if line]
        
        # Join with spaces (treating encoding as continuous stream) or keep newlines?
        # For TTS, it's often better to treat it as one block unless there looks like a real paragraph break.
        # Simple heuristic: Join all lines with space.
        
        result = ' '.join(non_empty_lines)
        
        # 4. Final fix for whitespace
        result = re.sub(r'\s+', ' ', result).strip()
        
        return result

    def split_sentences(self, text: str):
        """
        Splits text into sentences using basic heuristic, avoiding common abbreviations.
        F1 Fix: Don't split on 'Mr.', 'Dr.', 'Tp.', etc.
        """
        # Naive approach improved: Look for [.?!] followed by space and Capital letter? 
        # Vietnamese/English names might complicate this.
        # Let's use a negative lookbehind for common abbreviations if simple.
        # Or just split and then rejoin if short?
        
        # F1: Simple abbreviation list
        abbreviations = {'Mr', 'Mrs', 'Ms', 'Dr', 'Prof', 'Tp', 'Th', 'St'}
        
        # Split by punctuation
        # pattern = re.compile(r'([.?!…])\s+')
        # parts = pattern.split(text)
        
        # Better: match sentence ending punctuation NOT preceded by specific abbreviations?
        # Too complex for regex alone without full NLP. 
        # "Fix All" -> Let's implement a 'rejoin' logic.
        
        pattern = re.compile(r'([.?!…])\s+')
        parts = pattern.split(text)
        
        if len(parts) == 1:
            return parts
            
        sentences = []
        current_sent = ""
        
        # Iterate in pairs (content, delimiter)
        # Handle last part if odd
        count = len(parts)
        
        for i in range(0, count - 1, 2):
            content = parts[i]
            delimiter = parts[i+1]
            
            # check if content ends with abbreviation
            last_word = content.split()[-1] if content.split() else ""
            
            full_segment = current_sent + content + delimiter
            
            if last_word in abbreviations:
                # It's an abbreviation, don't break
                current_sent = full_segment + " "
            else:
                # It's a real sentence end
                sentences.append(full_segment.strip())
                current_sent = ""
        
        # Handle valid last part
        if count % 2 != 0:
            last_part = parts[-1]
            if current_sent:
                sentences.append((current_sent + last_part).strip())
            else:
                if last_part.strip():
                    sentences.append(last_part.strip())
        elif current_sent: # Trailing incomplete
            sentences.append(current_sent.strip())
            
        return sentences
