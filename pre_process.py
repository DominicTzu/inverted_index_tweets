import re
import regex
import bz2
import csv
import html


input = "tweets.csv"     
output = "cleaned_tweets.csv"
min_words = 3               
min_char = 15                
keep_hashtag = True
rm_duplicate = True
encoding = "utf-8"


#  collect all regex patterns using 'regex' module for better Unicode support
URL_RE = regex.compile(r"https?://\S+|www\.\S+", regex.UNICODE) # starting with http(s):// or www. (needs "\" to escape dot))
MENTION_RE = regex.compile(r"(?<!\w)@[\w_]+", regex.UNICODE)# ?<! to ensure @ is not preceded by a word character
TAG_RE = regex.compile(r"<[^>]+>", regex.UNICODE) # HTML tags,[^>]+ matches any character except >
CONTROL_RE = regex.compile(r"[\r\n\t]+", regex.UNICODE)
EMOJI_RE = regex.compile(r"\p{Emoji}+", regex.UNICODE)  # Unicode emoji characters
KEEP_CHARS_RE = regex.compile(r"[^\p{L}\p{M}\p{N}#\s]+", regex.UNICODE) # keep letters, marks, numbers, hashtags, and whitespace


def count_words(s: str) -> int:
    return len([p for p in s.split() if p.strip()])


# clean all unwanted parts from text
def clean_text(raw: list, keep_hashtags=True) -> str: 
    s=" ".join(text for text in raw) # join list of text into single string
    #print(type(s)) #  debug
    s = html.unescape(s) # convert HTML entities to normal characters
    s = TAG_RE.sub(" ", s)
    s = URL_RE.sub(" ", s)
    s = MENTION_RE.sub(" ", s)
    s = EMOJI_RE.sub(" ", s)
    s = CONTROL_RE.sub(" ", s)
    if not keep_hashtags:
        s = s.replace("#", " ")
    s = KEEP_CHARS_RE.sub(" ", s)
    s = regex.sub(r"\s+", " ", s).strip().lower() # sub all the whitespace with single space, then strip leading/trailing spaces, and convert to lower case
    return s


def process_bz2(in_data, out_csv):
    seen = set() # to track duplicates
    total = kept = short = malformed = dup = 0
    length_id = 0 # for debugging

    with open(in_data, "r", encoding=encoding, errors="replace") as fin, \
         open(out_csv, "w", encoding="utf-8", newline="") as fout: # \ means continue the line；replace errors during reading
        writer = csv.writer(fout) # create a csv writer object
        writer.writerow(["id", "userid", "username", "clean_text"]) # write header row

        for line in fin:
            total += 1
            line = line.strip()

            if not line:
                continue

            parts = line.split()
            #print(parts)
            if len(parts) < 6:
                malformed += 1 # not enough parts
                continue
  
            #   find id
            m_id = parts[3]
            #print(m_id)
            if not m_id:
                malformed += 1
                continue

            # split userid, username, text after id
            after_id = parts[4:]
            #print(after_id)
            

            # extract userid, username, text
            userid = after_id[0].lstrip("@")
            username = after_id[1]
            text = after_id[2:]
            #print(text)

            cleaned = clean_text(text, keep_hashtag)

            if count_words(cleaned) < min_words or len(cleaned) < min_char:
                short += 1
                continue

            key = (m_id, cleaned)
            if rm_duplicate and key in seen:
                dup += 1
                continue
            seen.add(key)

            writer.writerow([m_id, userid, username, cleaned])
            kept += 1


    print(f"总行数: {total}")
    print(f"保留: {kept}")
    print(f"短文本丢弃: {short}")
    print(f"格式异常: {malformed}")
    print(f"重复丢弃: {dup}")
    # print(length_id)
    # print(length_id==total) # for debugging

if __name__ == "__main__":
    process_bz2(input, output)