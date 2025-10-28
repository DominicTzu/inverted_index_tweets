# Inverted Index for Tweets

This project implements a **non-positional inverted index** in Python for a dataset of preprocessed tweets.  
It was created as part of an Information Retrieval course assignment.

## 📘 Overview

The system reads a CSV file containing tweet data and builds an inverted index that allows fast term-based queries.

For the data preprocessing part, all the URLs, Emojis, HTML tags, and mentions of other users are deleted. Tweets that are too short (less than 3 words and 15 characters) are also deleted.