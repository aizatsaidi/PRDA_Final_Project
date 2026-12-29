# Presentation Script

Text in *italics* is an action, not spoken. About 6 minutes of speaking, plus the live demo.

## Aizat (slides 1-6)

### Slide 1: Who walked past?

Good morning. I’m Aizat, and with me are Syabil and Izzuan. Our project detects, tracks and counts people in shopping mall video. The lines on this slide are real walking paths that our system tracked.

### Slide 2: The camera sees everyone

Malls want to know how many people visit and where they walk. The cameras are already there, but counting is hard for three reasons. People hide behind each other. A hidden person can come back with a new ID. And live video never waits for a slow system.

### Slide 3: Five goals we can measure

We have five objectives. We compare two detector sizes, compare the trackers, test three ways to count, study the errors, and build an app. We can check each one with evidence.

### Slide 4: From pixels to people

The system has four steps. First, a video comes in. Second, YOLO11 finds every person. Third, the tracker gives each person an ID and follows them. DeepSORT uses appearance and movement. ByteTrack uses movement and box overlap only. Last, we count people when their feet cross a line.

### Slide 5: A fair test

We used seven videos from the MOT17 dataset: four to train, one to validate and two to test. The test videos show a shop entrance and a mall, with 101 people. We tested six set-ups and changed only one part at a time, so the comparison is fair.

### Slide 6: Main finding

This is our main finding. The detector sets the accuracy: the small model scores 7.6 MOTA points higher than nano. The tracker sets the speed: ByteTrack runs at 61 frames per second, and DeepSORT at only 8. Syabil will show you the evidence.

## Syabil (slides 7-11)

### Slide 7: Small beats nano, if you have a GPU

Thank you, Aizat. The blue bars are the small model and the grey bars are nano. Small is better at both detection and tracking. On a GPU it is only a little slower. On a CPU, nano is about two and a half times faster. So we choose small if there is a GPU.

### Slide 8: Eight times faster, same accuracy

Now the trackers, using the same small detector. ByteTrack runs at about 61 frames per second, and DeepSORT at about 8. A live camera sends at least 25, so DeepSORT cannot keep up.

### Slide 9: Six set-ups, one best balance

Here are all six results. MOTA measures overall tracking errors, IDF1 measures how well each person keeps the same ID, and HOTA combines detection and tracking. Our pick is the blue row, small with ByteTrack. It has the best IDF1 and HOTA, and it is fast. DeepSORT made the same number of ID switches, 67, so its appearance model did not help here.

### Slide 10: Only ByteTrack reaches real time

This chart shows accuracy and speed together. Higher is more accurate, and further right is faster. Only the ByteTrack set-ups reach the blue real-time area. The hollow points are on a CPU, where neither model is fast enough.

### Slide 11: Real difference, or just luck?

We only had two test videos, so we checked whether the differences could be luck. We resampled the test videos 2,000 times. For small against nano, the bars stay away from zero, so that difference is real. For ByteTrack against DeepSORT, the bars touch zero, so it could be luck. That is why we chose ByteTrack for its speed, not its accuracy. Next, Izzuan will explain the counting.

## Izzuan (slides 12-16)

### Slide 12: Don’t count IDs, count crossings

Thank you, Syabil. The easy way to count visitors is to count the IDs. But a lost person gets a new ID, so that count was wrong by 73%. Ignoring short tracks brings the error down to 33%. Counting people who cross a line brings it down to 12%, so our app uses a line.

### Slide 13: People hide people

Here is a typical mistake. A small child walks between two adults and is almost hidden. ByteTrack loses the child, then gives a new ID, 26. DeepSORT makes the same mistake one frame later. If the detector cannot see a person, no tracker can follow them.

### Slide 14: Live demo

Now let me show you the app.

*Click the example mall video. Keep YOLO11 small and ByteTrack. Set the line to horizontal, position 0.8. Click Run.*

I choose a video, place the counting line, and click Run. The app now detects and tracks every person.

*Wait for the result, then point to each part.*

In this video, the app counted 44 crossings: 25 in and 19 out. This chart shows how crowded it gets, and this heatmap shows where people walk. We can also download the counts.

*If the demo fails, stay on this slide and say:*

This screenshot shows the result from our earlier run.

### Slide 15: What we can’t claim yet

Our project has limits. We tested on only two videos, and only one is inside a mall. We trained each model once, and used one type of GPU. Next, we would test more mall videos and compare our counts with manual counts.

### Slide 16: Our pick for a mall camera

To conclude, we recommend three things. Use YOLO11 small to detect, because it is more accurate. Use ByteTrack to track, because it is fast enough for a live camera. And count people crossing a line, not IDs. That is the end of our presentation.

## Everyone (slide 17)

### Slide 17: Thank you

Thank you for listening. We are happy to take your questions.

### Likely questions

- (Syabil) Why did you compare DeepSORT and ByteTrack? DeepSORT is in our title and uses appearance. ByteTrack is faster and uses only movement and overlap. Comparing them shows whether appearance is worth the extra time.
- (Syabil) Isn’t DeepSORT more accurate? Not clearly. The differences in our test could be luck, and DeepSORT is about eight times slower.
- (Aizat) Why did you use MOT17? Every person already has a box and an ID in every frame, so we can measure tracking errors properly.
- (Izzuan) What is your biggest limitation? We have only two test videos, and we did not check the demo video against a manual count.
- (Izzuan) Why is the ID count wrong? A person who is hidden can return with a new ID, so the same person is counted again.
