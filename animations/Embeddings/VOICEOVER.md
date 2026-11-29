# Voice-over script: Embeddings

Film length **3:19** (199.7 s), 18 lines, 414 words. Timecodes are from the 480p15 render; every line starts when its caption appears.

*Room* is the time until the next line starts. The pacing assumes 156 words a minute, so a line of *n* words wants about n / 2.6 seconds. A line marked **TIGHT** has less than that.

`voiceover.srt` holds the same lines as subtitles: load it next to the video to read along while recording.

## Intro  (0:00 to 0:13)

**0:00.0**  room 13.9 s, 9 words (about 3.5 s)

> How can a machine know what a word means?

## Point  (0:13 to 1:08)

**0:13.9**  room 11.5 s, 28 words (about 10.8 s)

> To a computer, a word is only letters, and letters say nothing about meaning. King and kind are one letter apart. King and queen share a single one.

**0:25.5**  room 8.2 s, 19 words (about 7.3 s)

> So an embedding model swaps the letters for numbers. This is king: three hundred of them, learned from text.

**0:33.7**  room 9.6 s, 23 words (about 8.8 s)

> Read them as coordinates, and the word becomes a point, in a space with three hundred directions. A drawing can only keep three.

**0:43.3**  room 13.0 s, 31 words (about 11.9 s)

> Do it for every word. Nobody tells the model where they belong: it reads six billion words of text, and words that keep the same company drift to the same place.

**0:56.3**  room 11.9 s, 26 words (about 10.0 s)

> And a map appears. Animals here, countries there, music over there. And right around king: queen, prince, monarch, throne. Close in space means close in meaning.

## Direction  (1:08 to 2:07)

**1:08.2**  room 6.9 s, 15 words (about 5.8 s)

> Pull four words out of the map, and lay them flat: man, woman, king, queen.

**1:15.1**  room 7.3 s, 17 words (about 6.5 s)

> The step from man to woman and the step from king to queen point the same way.

**1:22.3**  room 9.9 s, 24 words (about 9.2 s)

> So do prince to princess, uncle to aunt, actor to actress. That direction no longer belongs to a word. It carries an idea: gender.

**1:32.3**  room 14.6 s, 36 words (about 13.8 s)

> Which means you can calculate with meaning. King, minus man, plus woman: start at king, and take that step. You land on an empty spot, and the nearest word, besides the three you used, is queen.

**1:46.9**  room 20.8 s, 49 words (about 18.8 s)

> Other directions carry other ideas. Take the step from France to Paris, and start it from forty-three other countries: it lands on the capital thirty-five times. And when it misses, it usually finds the biggest city instead: Sydney, Toronto, Istanbul. A direction in space is a relation between meanings.

## Search  (2:07 to 2:46)

**2:07.7**  room 12.1 s, 29 words (about 11.2 s)

> Sentences work the same way. An embedding model reads a sentence or a page, and returns one point. Here are the hundred and twenty pages of a company handbook.

**2:19.7**  room 7.3 s, 17 words (about 6.5 s)

> A question is a text too. Embed it the same way, and it lands among the pages.

**2:27.0**  room 8.4 s, 20 words (about 7.7 s)

> Searching is now a measurement. How far is each page from the question? Sort by distance, and keep the closest.

**2:35.4**  room 11.2 s, 24 words (about 9.2 s)

> The winner shares no word with the question. The page that shares three of them comes second. It matched the meaning, not the words.

## Machines  (2:46 to 3:08)

**2:46.6**  room 7.3 s, 17 words (about 6.5 s)

> Hand the closest pages to a language model, and it answers from your own documents: retrieval-augmented generation.

**2:53.9**  room 6.9 s, 16 words (about 6.2 s)

> Measure from a page instead of a question, and you get recommendations: what to read next.

**3:00.7**  room 7.3 s, 14 words (about 5.4 s)

> An embedding turns meaning into geometry. And geometry is something a machine can compute.

## Outro  (3:08 to 3:19)

**3:08.1**  no narration (11.6 s).
