# NAME: RAHUL KUMAR SINGH
# UNI: rs4777

import math
import os
import os.path
import sys
from collections import Counter
from collections import defaultdict

"""
COMS W4705 - Natural Language Processing - Fall 2025 
Programming Homework 1 - Trigram Language Models
Daniel Bauer
"""

# NAME: RAHUL KUMAR SINGH
# UNI: rs4777

def corpus_reader(corpusfile, lexicon=None): 
    with open(corpusfile,'r') as corpus: 
        for line in corpus: 
            if line.strip():
                sequence = line.lower().strip().split()
                if lexicon: 
                    yield [word if word in lexicon else "UNK" for word in sequence]
                else: 
                    yield sequence

def get_lexicon(corpus):
    word_counts = defaultdict(int)
    for sentence in corpus:
        for word in sentence: 
            word_counts[word] += 1
    return set(word for word in word_counts if word_counts[word] > 1)  



def get_ngrams(sequence, n):
    """
    Given a sequence, this function should return a list of n-grams, where each n-gram is a Python tuple.
    This should work for arbitrary values of n >= 1 
    """
    # Check n
    if n<1:
        raise ValueError("n must be >= 1")

    ngrams = []
    ngramspadding = (["START"] * (n-1) + sequence + ["STOP"])
    for i in range(len(ngramspadding) - n + 1):
        ngram = tuple(ngramspadding[i:i+n])
        ngrams.append(ngram)

    return ngrams


class TrigramModel(object):
    
    def __init__(self, corpusfile):
    
        # Iterate through the corpus once to build a lexicon 
        generator = corpus_reader(corpusfile)
        self.lexicon = get_lexicon(generator)
        self.lexicon.add("UNK")
        self.lexicon.add("START")
        self.lexicon.add("STOP")

        # Now iterate through the corpus again and count ngrams
        generator = corpus_reader(corpusfile, self.lexicon)
        self.count_ngrams(corpus_reader(corpusfile, self.lexicon))

        self.total_no_of_words = sum(self.unigramcounts.values())
        self.vocabulary_size = len(self.lexicon) - 1


    def count_ngrams(self, corpus):
        """
        Given a corpus iterator, populate dictionaries of unigram, bigram,
        and trigram counts. 
        """
   
        self.unigramcounts = Counter()
        self.bigramcounts = Counter()
        self.trigramcounts = Counter()

        """
        One way to do this: 
        for sentence in corpus:
            # unigrams
            for tupl in get_ngrams(sentence,1):
                self.unigramcounts[tupl] = self.unigramcounts.get(tupl, 0) + 1

            for tupl in get_ngrams(sentence,2):
                self.bigramcounts[tupl] = self.bigramcounts.get(tupl, 0) + 1

            for tupl in get_ngrams(sentence,3):
                self.trigramcounts[tupl] = self.trigramcounts.get(tupl, 0) + 1
        """

        # Second way to do :
        for sentence in corpus:
            self.unigramcounts.update(get_ngrams(sentence,1))
            self.bigramcounts.update(get_ngrams(sentence,2))
            self.trigramcounts.update(get_ngrams(sentence,3))

        return

    def raw_trigram_probability(self,trigram):
        """
        Returns the raw (unsmoothed) trigram probability
        """

        count_of_trigrams = self.trigramcounts.get(trigram, 0)
        word1_word2 = (trigram[0], trigram[1])
        count_word1_word2 = self.bigramcounts.get(word1_word2, 0)

        if count_word1_word2 == 0:
            return 1 / self.vocabulary_size
        if count_of_trigrams == 0:
            return 1 / self.vocabulary_size
        return count_of_trigrams / count_word1_word2

    def raw_bigram_probability(self, bigram) -> float:
        """
        Returns the raw (unsmoothed) bigram probability
        """
        count_of_bigram = self.bigramcounts.get(bigram, 0)
        word1 = (bigram[0],)
        count_of_word1 = self.unigramcounts.get(word1, 0)
        if count_of_word1 == 0:
            return 1 / self.vocabulary_size
        return count_of_bigram / count_of_word1
    
    def raw_unigram_probability(self, unigram) -> float:
        """
        Returns the raw (unsmoothed) unigram probability.
        """
        count_of_unigram = self.unigramcounts.get(unigram, 0)
        return count_of_unigram / self.total_no_of_words if self.total_no_of_words > 0 else 0.0

    def generate_sentence(self,t=20): 
        """
        COMPLETE THIS METHOD (OPTIONAL)
        Generate a random sentence from the trigram model. t specifies the
        max length, but the sentence may be shorter if STOP is reached.
        """
        return result

    def smoothed_trigram_probability(self, trigram):
        """
        Returns the smoothed trigram probability (using linear interpolation). 
        """
        lambda1 = 1/3.0
        lambda2 = 1/3.0
        lambda3 = 1/3.0

        word1 = trigram[0] # I
        word2 = trigram[1] # like
        word3 = trigram[2] # dogs

        probability_trigram = self.raw_trigram_probability((word1,word2,word3))
        probability_bigram = self.raw_bigram_probability((word2,word3))
        probability_unigram = self.raw_unigram_probability((word3,))
        return lambda1 * probability_trigram + lambda2 * probability_bigram + lambda3 * probability_unigram
        
    def sentence_logprob(self, sentence):
        """
        Returns the log probability of an entire sequence.
        """
        log_probability = 0
        trigrams = get_ngrams(sentence,3)

        for trigram in trigrams:
            probability = self.smoothed_trigram_probability(trigram)
            if probability > 0:
                log_probability += math.log2(probability)
            else:
                return float("-inf")
        return log_probability

    def perplexity(self, corpus):
        """
        Returns the log probability of an entire sequence.
        """
        total_log_probability = 0.0
        total_tokens = 0

        for sentence in corpus:
            total_log_probability += self.sentence_logprob(sentence)
            total_tokens += len(sentence) + 1

        average_log_probability = total_log_probability / total_tokens
        return math.pow(2, -average_log_probability)


def essay_scoring_experiment(training_file1, training_file2, testdir1, testdir2):

        model1 = TrigramModel(training_file1)
        model2 = TrigramModel(training_file2)

        total = 0
        correct = 0       
 
        for f in os.listdir(testdir1):
            pp1 = model1.perplexity(
                corpus_reader(os.path.join(testdir1, f), model1.lexicon)
            )
            pp2 = model2.perplexity(
                corpus_reader(os.path.join(testdir1, f), model2.lexicon)
            )
            prediction_is = "high" if pp1 < pp2 else "low"
            if prediction_is == "high":
                correct += 1
            total += 1
    
        for f in os.listdir(testdir2):
            pp1 = model1.perplexity(
                corpus_reader(os.path.join(testdir2, f), model1.lexicon)
            )
            pp2 = model2.perplexity(
                corpus_reader(os.path.join(testdir2, f), model2.lexicon)
            )
            prediction_is = "high" if pp1 < pp2 else "low"
            if prediction_is == "low":
                correct += 1
            total += 1
        
        return correct / total if total > 0 else 0.0

if __name__ == "__main__":
    model = TrigramModel(sys.argv[2])

    # put test code here...
    """   
       Below are the test cases: 
       PLEASE UNCOMMENT TO run THESE Test, these tests match the examples given in the assignment questions  
    """
    """
    expected = [('natural',), ('language',), ('processing',), ('STOP',)]
    result = get_ngrams(["natural", "language", "processing"], 1)
    if result == expected:
        print("Test Case 1: get_ngrams passed for unigram")
    else:
        print("Test Case 1: get_ngrams test failed for unigram")

    expected = [('START', 'natural'), ('natural', 'language'), ('language', 'processing'), ('processing', 'STOP')]
    result = get_ngrams(["natural", "language", "processing"], 2)
    if result == expected:
        print("Test Case 2: get_ngrams passed for bigram")
    else:
        print("Test Case 2: get_ngrams failed for bigram")

    expected = [('START', 'START', 'natural'), ('START', 'natural', 'language'), ('natural', 'language', 'processing'),
                ('language', 'processing', 'STOP')]
    result = get_ngrams(["natural", "language", "processing"], 3)
    if result == expected:
        print("Test Case 3: get_ngrams passed for trigram")
    else:
        print("Test Case 3: get_ngrams failed for trigram")

    print("\nunigram count for ('the',):", model.unigramcounts.get(('the',), 0))
    print("bigram count for ('in','the'):", model.bigramcounts.get(('START', 'the'), 0))
    print("trigram count for ('one','of','the'):", model.trigramcounts[('START', 'START', 'the')])
    
    """

    """   
     Below tests have also been verified as per assignment suggestions.
    """
    # dev_corpus = corpus_reader(sys.argv[1], model.lexicon)
    # pp = model.perplexity(dev_corpus)
    # print(pp)
    #
    # #Testing perplexity:
    # dev_corpus = corpus_reader(sys.argv[2], model.lexicon)
    # pp = model.perplexity(dev_corpus)
    # print(pp)

    #Essay scoring experiment:
    acc = essay_scoring_experiment(
        './ets_toefl_data/train_high.txt',
        './ets_toefl_data/train_low.txt',
        "./ets_toefl_data/test_high",
        "./ets_toefl_data/test_low")

    print(f"\nThe accuracy of the prediction is: {acc:.6f} or {acc * 100:.4f} %")

#NAME: RAHUL KUMAR SINGH
#UNI: rs4777