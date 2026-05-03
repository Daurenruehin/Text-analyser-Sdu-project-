import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib

# Пример данных (20 детей + 20 взрослых – показательная выборка)
data = {
    'text': [
        # Детские тексты (ребёнок 6-12 лет)
        "I like to play with my dog. He is brown and funny.",
        "My mom made pizza today. It was yummy!",
        "My best friend is Tom. We go to school together.",
        "I have a red bicycle. I ride it after homework.",
        "The cat is sleeping on the sofa. Shh, don't wake her.",
        "I love ice cream. Chocolate is the best.",
        "My teacher gave me a star sticker. I am happy.",
        "Yesterday I watched a cartoon about a rabbit.",
        "I want a new toy for my birthday.",
        "The sky is blue and the grass is green.",
        "We have a pet fish. Its name is Bubbles.",
        "I can count to one hundred!",
        "My dad reads me a story every night.",
        "I don't like broccoli. It tastes bad.",
        "Let's go to the playground. I like the swing.",
        "The sun is shining. Let's play outside.",
        "I wrote a letter to Santa Claus.",
        "My sister is annoying but I love her.",
        "I learned to tie my shoes today.",
        "The moon looks like a banana.",
        # Взрослые тексты (обсуждение работы, новости, планы)
        "After reviewing the quarterly report, we need to optimize our supply chain.",
        "The central bank announced a 0.25% interest rate hike to curb inflation.",
        "I have a meeting at 3 PM regarding the new software deployment.",
        "Please find attached the revised contract for your signature.",
        "According to the study, regular exercise reduces cardiovascular risks by 30%.",
        "We should consider migrating our legacy systems to the cloud.",
        "The GDP growth exceeded expectations this quarter.",
        "I would like to discuss the budget allocation for marketing.",
        "As per our previous conversation, I've scheduled the audit for Monday.",
        "The new policy will take effect on January 1st.",
        "Could you send me the latest sales figures?",
        "The project deadline has been moved to next Friday.",
        "We need to hire a remote developer for the frontend role.",
        "Let's analyze the customer feedback to improve retention.",
        "The stock market closed with mixed results today.",
        "I completed the certification course on data science.",
        "The board approved the merger with the competitor.",
        "Our net profit increased by 15% year over year.",
        "Please ensure all documents are notarized before submission.",
        "The weather forecast predicts thunderstorms in the afternoon."
    ],
    'label': [0]*20 + [1]*20   # 0 = ребёнок, 1 = взрослый
}
df = pd.DataFrame(data)

# Сохраняем CSV (для воспроизводимости)
df.to_csv('child_adult_data.csv', index=False)

# Векторизация
vectorizer = TfidfVectorizer(max_features=500, stop_words='english')
X = vectorizer.fit_transform(df['text'])
y = df['label']

# Разделение на train/test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Обучение модели
model = LogisticRegression()
model.fit(X_train, y_train)

# Оценка
y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f'Accuracy: {acc:.2f}')
print(classification_report(y_test, y_pred, target_names=['Child', 'Adult']))

# Сохранение модели и векторизатора
joblib.dump(model, 'model.pkl')
joblib.dump(vectorizer, 'vectorizer.pkl')