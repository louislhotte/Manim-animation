# Voice-over script: VP vs VNP

Film length **5:05** (305.7 s), 26 lines, 652 words. Timecodes are from the 1080p60 render; every line starts when its caption appears.

*Room* is the time until the next line starts. The pacing assumes 156 words a minute, so a line of *n* words wants about n / 2.6 seconds. A line marked **TIGHT** has less than that.

`voiceover.srt` holds the same lines as subtitles: load it next to the video to read along while recording.

## Intro  (0:00 to 0:13)

**0:00.0**  room 14.0 s, 25 words (about 9.6 s)

> In nineteen seventy-nine, Leslie Valiant asked an algebra version of P versus NP. It comes down to two formulas that differ only in their signs.

## Signs  (0:13 to 0:46)

**0:14.9**  room 9.2 s, 22 words (about 8.5 s)

> Take a square of numbers. Pick one number in every row and every column: for three by three, there are six ways.

**0:24.1**  room 6.6 s, 15 words (about 5.8 s)

> Multiply each pick, and add up the six products. That is the permanent: here, seventy-five.

**0:30.7**  room 9.5 s, 23 words (about 8.8 s)

> The determinant uses the same six products, but subtracts three of them. Add them up with their signs, and it comes to five.

**0:40.2**  room 6.1 s, 11 words (about 4.2 s)

> Same ingredients, different signs. That small difference is the whole story.

## Shortcut  (0:46 to 1:37)

**0:48.1**  room 9.6 s, 23 words (about 8.8 s)

> Subtract twice the first row from the second. Every product changes, but the determinant stays at five. The permanent drops to minus thirteen.

**0:57.6**  room 9.9 s, 24 words (about 9.2 s)

> Repeat this, row after row, until the square becomes a triangle. Five products are now zero, and the determinant is just the diagonal: five.

**1:07.5**  room 9.5 s, 22 words (about 8.5 s)

> The permanent got lost along the way: it ends at five, not seventy-five. For the permanent, no shortcut like this is known.

**1:17.1**  room 11.5 s, 28 words (about 10.8 s)

> So the costs split. Elimination takes about n cubed steps. For the permanent, Ryser's method takes more than two to the n, and nothing much faster is known.

**1:28.5**  room 8.8 s, 18 words (about 6.9 s)

> At fifty by fifty, that is a hundred and twenty-five thousand steps, against more than a million billion.

## Valiant  (1:37 to 2:43)

**1:38.3**  room 11.4 s, 24 words (about 9.2 s)

> Valiant made this precise. A circuit only adds, subtracts and multiplies, and its size counts the operations. This one computes the determinant with fourteen.

**1:49.7**  room 17.2 s, 43 words (about 16.5 s)

> Turn its minus signs into plus signs, and the same circuit computes the permanent. That works on slow circuits like this one. The fast ones we know rely on the minus signs to cancel terms: flip them, and you don't get the permanent.

**2:07.0**  room 9.5 s, 22 words (about 8.5 s)

> VP collects the polynomials whose circuits stay small, growing at most like a power of n. The determinant is one of them.

**2:16.5**  room 9.5 s, 21 words (about 8.1 s)

> VNP collects huge sums of easy terms, like the products of the permanent: six, then twenty-four, then a hundred and twenty.

**2:26.1**  room 17.3 s, 33 words (about 12.7 s)

> Valiant proved that, over the usual numbers, the permanent is the hardest family in VNP: if it had small circuits, all of VNP would. His conjecture: it does not. VP is not VNP.

## Disguise  (2:43 to 3:41)

**2:44.3**  room 9.2 s, 22 words (about 8.5 s)

> Here is the question as a picture. Can a permanent be written as a determinant, using only its own entries and constants?

**2:53.4**  room 9.2 s, 22 words (about 8.5 s)

> For two by two, yes: flip one sign. a d plus b c is the determinant of a, minus b, c, d.

**3:02.6**  room 14.5 s, 36 words (about 13.8 s)

> For three by three, no choice of signs works. Each number sits in two picks, so a flip changes two signs at once: the number of minus signs, three at the start, stays odd, never zero.

**3:17.1**  room 10.2 s, 22 words (about 8.5 s)

> A bigger square can do it. This seven by seven determinant equals the three by three permanent, and no smaller square can.

**3:27.3**  room 14.6 s, 30 words (about 11.5 s)

> The same method needs fifteen for four by four, thirty-one for five: about double each time. If VP is not VNP, the smallest square must outgrow every power of n.

## Claim  (3:41 to 4:54)

**3:42.8**  room 14.9 s, 32 words (about 12.3 s)

> On the twenty-third of November, twenty twenty-six, Anthropic posted a seventy-page paper credited to Claude, claiming VP is not VNP over every field. The same day, OpenAI posted its own claimed proof.

**3:57.7**  room 14.9 s, 37 words (about 14.2 s)

> Anthropic's claim: over the real numbers, a circuit for a large m by m permanent needs more than m to the power c times the cube root of log m gates, for some fixed c above zero.

**4:12.7**  room 10.7 s, 26 words (about 10.0 s)

> That exponent keeps growing, so eventually it beats every power of m. Before this, no one had proven more than about m squared times log m.

**4:23.4**  room 11.5 s, 28 words (about 10.8 s)

> Both proofs come in Lean, a language in which a computer checks every step. Here is the permanent, as Anthropic's files define it, and the statement they prove.

**4:34.9**  room 12.2 s, 30 words (about 11.5 s)

> But no computer checks that it means what Valiant meant. Anthropic says no human mathematician has checked the proof, and as of November twenty-eighth, no independent check has been published.

**4:47.1**  room 6.9 s, 13 words (about 5.0 s)

> If it holds, the signs truly matter. P versus NP, though, stays open.

## Outro  (4:54 to 5:05)

**4:54.0**  no narration (11.7 s).
