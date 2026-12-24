import json
from pathlib import Path
p = Path("heartBeatMonitor.ipynb")
nb = json.loads(p.read_text(encoding="utf8"))
cells = nb["cells"][:2]
def add(kind, source):
    cell = dict(cell_type=kind, id=f"ecg-{len(cells)}", metadata={}, source=source.splitlines(True))
    if kind=="code":
        cell.update(outputs=[], execution_count=None)
    cells.append(cell)
def step(title, body):
    add("markdown", "### "+title)
    add("code", body)

step("""1. Choose a section of record 205

Run each cell with **Shift + Enter**. We'll start five seconds before 4:50. WFDB reads the binary signal using the header, so we give it the file path without an extension.""", """from pathlib import Path
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import wfdb

folder = Path("mit-bih-arrhythmia-database-1.0.0")
if not folder.exists():  # If Jupyter started in the project root
    folder = Path("MainProject") / folder

record_id = "205"
sourceData = str(folder / record_id)
start_seconds = 4 * 60 + 45
duration = 10

# Read a single sample to inspect the header
preview = wfdb.read_record(sourceData, layout="uniform", stop=1)
sample_rate = int(preview.metadata.fs)
channels = [channel.name for channel in preview.metadata.signals]
print(sample_rate, "samples per second per channel", channels)""")

step("""2. Load and check the signal

Multiply seconds by the sampling rate to get sample positions. The stop position is excluded. Expect 3,600 rows and two columns for this clip.""", """start = start_seconds * sample_rate
stop = start + duration * sample_rate
record = wfdb.read_record(sourceData, layout="uniform", start=start, stop=stop)
values = record.signals.values
print(values.shape)
print(values[:5])""")

step("""3. Build a DataFrame

Like the sine wave in Lesson 7, each row needs a time and a voltage. This time we take the voltage from the MLII channel. Keep the original sample number so we can match the labels later.""", """samples = np.arange(start, stop)
df = pd.DataFrame({
    "sample": samples,
    "time": samples / sample_rate,
    "voltage": values[:, channels.index("MLII")]
})
print(df.shape)
print(df.isna().sum())
df.head()""")

step("""4. Match annotations by sample number

The .atr file only labels certain samples. A left join keeps every ECG reading and adds a label wherever the sample numbers match. Empty annotation cells are expected.""", """annotations = wfdb.read_annotations(sourceData + ".atr", start=start, stop=stop)
labels = pd.DataFrame({
    "sample": annotations.sample_indices,
    "annotation": annotations.symbols
})
ecg = df.merge(labels, how="left", on="sample", validate="one_to_one")
print(ecg["annotation"].value_counts())
ecg.dropna(subset=["annotation"]).head()""")

step("""5. Plot the whole clip first

Check the waveform and the orange markers. Hover over one to read the original annotation. The default clip has 17 markers, all labelled N.""", """marked = ecg.dropna(subset=["annotation"])
overview = px.line(ecg, x="time", y="voltage", title=f"Record {record_id} · MLII",
                   labels={"time": "Recording time (s)", "voltage": "Voltage (mV)"})
overview.add_scatter(x=marked["time"], y=marked["voltage"], mode="markers",
                     marker=dict(color="#df7310", size=8), text=marked["annotation"],
                     hovertemplate="%{x:.3f} s · %{text}<extra></extra>", showlegend=False)
overview.show()""")

step("""6. Make one two-second window

The first window contains 720 samples. At 20 frames per second we advance 18 samples per frame. We still draw every sample in the window.""", """window_seconds = 2
window_samples = window_seconds * sample_rate
fps = 20
samples_per_frame = round(sample_rate / fps)
frame_duration = round(1000 * samples_per_frame / sample_rate)

def waveform(offset):
    chunk = ecg.iloc[offset:offset + window_samples]
    return go.Scatter(x=chunk["time"], y=chunk["voltage"], mode="lines",
                      line=dict(color="#087e78", width=2), name="MLII")

fig = go.Figure(data=[waveform(0)])
fig.update_layout(template="plotly_white", title=f"Record {record_id} · MLII playback",
                  xaxis_title="Recording time (s)", yaxis_title="Voltage (mV)")
fig.update_xaxes(range=[start_seconds, start_seconds + window_seconds])
fig.update_yaxes(range=[ecg["voltage"].min() - 0.1, ecg["voltage"].max() + 0.1])
fig.show()""")

step("""7. Slide the window

Move the line and the time axis together. Keep the voltage scale fixed so the peaks stay comparable. Expect 161 frames including the first window.""", """frames = []
for offset in range(0, len(ecg) - window_samples + 1, samples_per_frame):
    left = start_seconds + offset / sample_rate
    frames.append(go.Frame(
        name=str(offset),
        data=[waveform(offset)],
        layout=go.Layout(xaxis=dict(range=[left, left + window_seconds]))
    ))

fig.frames = frames
print(len(frames), "frames")""")

step("""8. Play the recording

Press **Play** below the cell output, then **Pause** to inspect a section. Playback speed depends on your device. To explore another section, change `start_seconds` in Step 1 and rerun the cells.""", """play = dict(mode="immediate", fromcurrent=True,
            frame=dict(duration=frame_duration, redraw=True),
            transition=dict(duration=0))
pause = dict(mode="immediate", frame=dict(duration=0), transition=dict(duration=0))

fig.update_layout(updatemenus=[dict(
    type="buttons", direction="right", x=0, xanchor="left", y=-0.22,
    buttons=[
        dict(label="Play", method="animate", args=[None, play]),
        dict(label="Pause", method="animate", args=[[None], pause])
    ]
)], margin=dict(b=120))
fig.show()""")
nb["cells"]=cells
p.write_text(json.dumps(nb, indent=1, ensure_ascii=False)+"\n", encoding="utf8")
