import matplotlib.pyplot as plt
import numpy as np
import string
import emoji
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from nltk.corpus import stopwords
import re

# Eğitim verisini yükleme
with open('selenium_scripts/Train.txt', encoding='utf-8') as file:
    train_text = file.read().lower()

# Noktalama işaretleri ve rakamları kaldırma
replace_table = str.maketrans('', '', string.punctuation + string.digits)
# Remove comma from the translation table
replace_table[ord(',')] = ','
cleaned_train_text = train_text.translate(replace_table)
cleaned_train_text = emoji.replace_emoji(cleaned_train_text, replace='')

# Stop words listesi hazırlama
stop_words = set(stopwords.words('turkish'))
stop_words = list(stop_words)  # Burada stop_words'ü listeye dönüştürüyoruz

# Eğitim verisini kelimeler halinde bölme
train_sentences = cleaned_train_text.split('\n')

# Eğitim verisinden cümle ve etiket ayırma
train_data = []
train_labels = []
sentiment_words = ["olumlu", "tarafsız", "olumsuz"]

for sentence in train_sentences:
    words = sentence.split(",")
    label = None
    clean_sentence = []

    for word in words:
        if word in sentiment_words:
            label = word
        else:
            clean_sentence.append(word)
    
    if label:
        clean_sentence_str = ' '.join(clean_sentence)
        train_data.append(clean_sentence_str)
        train_labels.append(label)

# Test verisini yükleme
with open('Combined_Comments.txt', encoding='utf-8') as file:
    comments_text = file.read().lower()

# Test verisini temizleme
cleaned_comments_text = comments_text.translate(replace_table)
cleaned_comments_text = emoji.replace_emoji(cleaned_comments_text, replace='')
cleaned_comments_text = re.sub(r'http\S+|www.\S+', '', cleaned_comments_text)
 
# Split the text into lines
lines = cleaned_comments_text.strip().split('\n')
# Process each line: remove unnecessary spaces and filter out lines with only one word
processed_lines = [line.strip() for line in lines if len(line.split()) > 1]
# Join the processed lines back into a single string
cleaned_comments_text = '\n'.join(processed_lines)

def trim_spaces(input_string):
    # Remove leading and trailing spaces
    trimmed_string = input_string.strip()
    
    # Replace multiple spaces with a single space
    single_spaced_string = re.sub(r'\s+', ' ', trimmed_string)
    
    return single_spaced_string

# Test verisini cümleler halinde bölme
test_sentences = cleaned_comments_text.split('\n')
for sentence in test_sentences:
    if sentence == '':
        test_sentences.remove(sentence)
    sentence = trim_spaces(sentence)    

# TF-IDF ve Naive Bayes Pipeline oluşturma
model = make_pipeline(TfidfVectorizer(stop_words=stop_words), MultinomialNB())

# Modeli eğitme
model.fit(train_data, train_labels)

# Test verisi üzerinde tahmin yapma
try:
    predicted_labels = model.predict(test_sentences)
    predicted_probs = model.predict_proba(test_sentences)

    # "Olumlu" ve "Olumsuz" sınıfı için olasılıkları al
    positive_class_index = model.classes_.tolist().index('olumlu')
    negative_class_index = model.classes_.tolist().index('olumsuz')
    positive_probs = predicted_probs[:, positive_class_index]
    negative_probs = predicted_probs[:, negative_class_index]

    # En yüksek 5 olumlu ve 5 olumsuz skora sahip yorumları bul
    top_5_positive_indices = np.argsort(positive_probs)[-5:][::-1]
    top_5_negative_indices = np.argsort(negative_probs)[-5:][::-1]

    top_5_positive_sentences = [test_sentences[i] for i in top_5_positive_indices]
    top_5_positive_scores = [positive_probs[i] for i in top_5_positive_indices]

    top_5_negative_sentences = [test_sentences[i] for i in top_5_negative_indices]
    top_5_negative_scores = [negative_probs[i] for i in top_5_negative_indices]

    # En yüksek 5 olumlu ve olumsuz yorumu dosyaya yazma
    with open("Top_Comments.txt", "w", encoding="UTF-8") as file:
        file.write("5 olumlu yorum:\n")
        for sentence, score in zip(top_5_positive_sentences, top_5_positive_scores):
            file.write(f"Yorum: {sentence}\n")
        file.write("\n5 olumsuz yorum:\n")
        for sentence, score in zip(top_5_negative_sentences, top_5_negative_scores):
            file.write(f"Yorum: {sentence}\n")
            
    with open("new_TrainData.txt","w",encoding= "UTF-8") as file:
        for sentence, label in zip(test_sentences, predicted_labels):
            file.write(f"{sentence},{label}\n")

    labels = ['olumlu', 'olumsuz', 'tarafsız']
    counts = [np.sum(predicted_labels == label) for label in labels]
    total_comments = len(predicted_labels)

    # Create figure and grid layout
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))

    # Plot the pie chart on the left
    ax1.pie(counts, labels=labels, autopct='%1.1f%%', startangle=90)
    ax1.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    ax1.set_title('Sentiment Analysis Results')

    # Display total comments, olumlu, and olumsuz counts on the right
    ax2.text(0.5, 0.8, f'Total Comments: {total_comments}', ha='center', va='center', fontsize=12)
    ax2.text(0.5, 0.6, f'Olumlu: {counts[0]}', ha='center', va='center', fontsize=12)
    ax2.text(0.5, 0.4, f'Olumsuz: {counts[1]}', ha='center', va='center', fontsize=12)
    ax2.axis('off')  # Turn off axis for cleaner appearance

except Exception as e:
    print(f"Error: {e}")

# Adjust layout
plt.tight_layout()

plt.savefig('Sentiment_Analysis_Results.png', format='png')
