# Record 205 • ECG rate review

**Question.** Why can the animation end at 150 BPM when the closely spaced beats on the graph look like 206 BPM?

**Finding.** Both measurements fit the reference ECG. The animation counts all annotated beats over six seconds of recording time. The higher figure describes just five short intervals inside a rapid sequence. The five-second sweep only shows part of the six-second count. The main issue is that the bare label “BPM” hides that distinction.

## What the source says

The [MIT-BIH record directory, entry 205](https://physionet.org/physiobank/database/html/mitdbdir/records.htm#205) identifies two episodes of ventricular tachycardia near 04:57. PhysioNet lists eight and ten beats. Its rate range for ventricular tachycardia across the **whole record** reaches 216 BPM. These are the database authors' classifications. The animation performs no rhythm diagnosis.

I decoded the local `205.atr` separately from the notebook. The first highlighted V at 04:57.250 is an isolated annotated beat before the two runs. The rhythm flags and the beat timestamps answer different questions.

| Reference rhythm interval | First and last beat | Beat labels | Rate using mean RR |
|---|---|---|---:|
| 04:58.781–05:01.806 | 04:58.972–05:01.289 | 8 V | 181.3 BPM |
| 05:03.025–05:06.311 | 05:03.200–05:05.900 | 1 F and 9 V | 200.0 BPM |

The second rate uses nine intervals spanning exactly 2.700 seconds. The reference rhythm changes back to sinus rhythm before the animation ends, while the trailing count still contains much of the fast run. A displayed rate of 150 at the end cannot tell you that VT is still present.

## Reconstructing the readings

| Question | Evidence | Result |
|---|---|---:|
| What does the current counter show at 05:07? | 05:01–05:07 contains 4 N, 10 V and 1 F. Multiply 15 by 10. | 150 BPM |
| What would the earlier five-second method show? | 05:02–05:07 contains 3 N, 9 V and 1 F. Multiply 13 by 12. | 156 BPM |
| What was the rate for V4 through V9 of the second run? | Five intervals between sample 109599 and 110124. Divide 60 by the mean RR in seconds. | 205.7 BPM |
| What if each interval is converted to BPM before averaging? | Arithmetic mean of the five individual rates for those same beats. | 206.3 BPM |
| What about the six most recent beats at the actual end? | These include two subsequent N beats. Five intervals span 1.992 seconds. | 150.6 BPM via mean RR |
| What was the highest six-second readout? | Frame 418, ending at 05:05.933, contains 17 beats. Frames 417 and 419 each contain 16. | 170 BPM |

The old five-second calculation explains how 156 could arise. I cannot establish which version produced the screenshot from the quoted text alone. No frame of the current export displays 156. The six-second method has 10 BPM steps, and a single beat crossing a boundary changes the result by 10. The brief 170 is sensitive to the exact window position. It does not establish a distinct physiological acceleration.

The five sample gaps for V4–V9 are 107, 95, 105, 112 and 106 at 360 samples/second. The mean is 105 samples or 291.67 ms. The six beats define five intervals, so there is no sixth interval in that calculation. One must also distinguish the average of the reciprocals from the reciprocal of the average.

## Checks performed

1. **Files and timing.** I read both channels in [WFDB format 212](https://physionet.org/physiotools/wag/signal-5.htm) and verified their first samples and both header checksums. Record 205 contains 650,000 samples per channel at 360 Hz. The clip starts at sample 105120 and stops before 110520. The 5,400 samples span 15 seconds. The display advances 12 samples per frame, giving 450 frames at a target of 30 fps. Rendering performance can alter wall-clock playback. The calculations use recording time.
2. **Annotations.** I decoded [MIT annotations](https://physionet.org/physiotools/wag/annot-5.htm) directly. The 37 entries in this clip are 13 N, 18 V, 1 A, 1 F and 4 rhythm changes. The first four types represent beats. The four changes are excluded. A fusion beat counts once. The cumulative counter shows 20 selected events across the clip. It deliberately omits N. The [MIT-BIH annotation key](https://physionet.org/physiobank/database/html/mitdbdir/intro.htm) explains the symbols and timing. The complete-record count of 2,656 beats agrees with the directory.
3. **Frame data.** The notebook's saved HTML matches the standalone export. For all 450 stored frames I checked the smoothed V1 samples, eraser gap, event times and labels, cumulative counts, clock, and six-second BPM against the independently decoded samples. All passed. The first 179 frames show a placeholder. The first numerical estimate is 90 at 04:58. The 271 numerical values all match the sample-based calculation. This checks stored data, not the frame rate on a particular computer.
4. **Independent signal check.** On each unfiltered lead separately I looked for clusters of rapid voltage change. I squared five-sample differences, summed over 31 samples, then kept local maxima above 7.5% of the largest local score with more than 72 samples of separation. I used 100 samples of margin either side, then kept only candidates in the clip. Thresholds were explored on this clip. Both leads produced 33 candidates, including 15 in the last six seconds. The largest timing differences from the annotations were 4 samples on MLII and 17 on V1. Small offsets near a window edge shift individual frame counts. This is an exploratory consistency check on one clip, not clinical validation of a detector.
5. **Filtering and display.** The five-point centred moving average affects only the drawing. In 250 ms windows around 32 beats with full data, the median peak-to-trough reduction was about 15.1% for the 12 measurable N beats and 2.4% for the 18 V beats. This uses 45 samples before through 44 after each beat. The last beat is too near the end for that comparison. The voltage range in each window includes noise and other waveform features. It is not a clinical R-wave amplitude measurement. The first and last two smoothed samples are undefined. The last N annotation is at 05:06.994, two samples from the end, and its centre is among the blanked points. It still contributes to the count. Some beats are also temporarily hidden by the sweep. The [ECG technology recommendations](https://www.jacc.org/doi/10.1016/j.jacc.2007.01.024) discuss waveform distortion from filtering. A 5% equipment test limit cannot certify this smoothing choice.

## Recommendations for a teaching animation

- Keep the estimate if the aim is a short retrospective summary. Label it **Estimated ventricular rate · last 6 s**. State that the counter uses reference annotations, including normal beats. Describe the five-second axis as the sweep duration. A [six-second count](https://ilearn.courses.med.fiu.edu/published/Essential_ECG/ECG_intro/rate2.html) is an approximate strip-reading method. Commercial monitors can use different methods, as illustrated by the [Philips heart-rate averaging specification, page 8](https://www.documents.philips.com/assets/Addendum/20241014/f25be5ef073c4df8997bb20900d4dda0.pdf?feed=ifu_docs_feed#page=8).
- To describe a short run, report its first-to-last beat rate separately using the [RR interval method](https://www.meddean.luc.edu/lumen/meded/medicine/skills/ekg/les1prnt.htm). Keep the reference rhythm label separate from the rate. An ECG records electrical activity, so a pulse or circulatory status cannot be verified from this signal alone.
- For this record explicitly select N, A, V and F when computing the rate. Excluding only “+” works in these 15 seconds but other parts contain non-beat entries. For other records, use an appropriate full beat-code list. Work with integer sample indices when possible. With end sample E excluded, count beats with E − 2160 ≤ sample < E. This reproduces the notebook here.
- Keep a raw comparison available and identify the smoothed trace. If retaining the centred filter, use two extra samples either side before trimming to the required clip. The plot's minor grid represents 40 ms by 0.1 mV. A resizable screen does not guarantee physical millimetres.

## Files

- [beats.csv](beats.csv) contains all beat timestamps, single-interval rates, raw lead candidates and waveform comparisons.
- [frames.csv](frames.csv) contains one row per frame, numbered from 1. The clock in this file truncates to milliseconds. The end sample is exact. The separate six-beat calculation uses the last five complete intervals.
- [raw-ecg.csv](raw-ecg.csv) contains all 5,400 samples of both leads in mV, the smoothed V1 trace, annotations and rhythm transitions. Time is in seconds from the recording start. Blank annotation cells mean no annotation at that sample.

Source data extracted from Moody and Mark, [MIT-BIH Arrhythmia Database v1.0.0](https://doi.org/10.13026/C2F305), record 205, PhysioNet. [Open Data Commons Attribution License v1.0](https://opendatacommons.org/licenses/by/1-0/). The database authors supplied the reference annotations. The comparisons and display checks are derived calculations.
