"""Music routing tests. No output device or player settings are changed."""
import json
import time
import unittest
import wave
from unittest.mock import patch,Mock
import numpy as np
import play
from game_audio import GameAudio, layers, TRACK, FRAMES, PRIORITY
from sound_events import REGIONS

class MusicTests(unittest.TestCase):
    def setUp(self):
        self.audio=GameAudio()
        self.audio.enabled=True
        self.audio.volume=self.audio.combat.volume=80
        self.bank=json.loads(TRACK.with_name('bank.json').read_text('utf8'))

    def test_routes(self):
        self.assertEqual(layers(('',0,0),0),{})
        self.assertEqual(layers(('menu',0,0),0),{'menu':1})
        for base in set(REGIONS.values())|{'ii_manor','携珠逃亡'}:
            for mode in range(7):
                track,=layers((base,mode,0),0)
                self.assertIn(track,self.bank)
                self.assertEqual(track==base,mode==0)
            for mode,timeout in ((5,10),(6,16)):
                self.assertEqual(layers((base,mode,0),timeout+1),{base:1})
        self.assertEqual(set(PRIORITY),{k for k,v in self.bank.items() if v[0][2]=='07'}-{'携珠逃亡'})

    def test_single_source(self):
        # Each track has a distinct stereo direction. Any crossfade fails.
        wav=Mock()
        wav.readframes.return_value=np.tile(np.array([10000,0],'<i2'),(FRAMES*2,1)).tobytes()
        bank={}
        data=[]
        for key,category,signal in [('ii_vault','bg',[0,10000]),('beat_vault','bg',[10000,0]),
                                    ('沿阶上行','07',[10000,0]),('取得神器','07',[0,10000]),
                                    ('点击','06',[10000,0])]:
            n=FRAMES*12+51
            bank[key]=[(len(data)*n,n,category,None)]
            data.append(np.tile(np.array(signal,'<i2'),(n,1)))
        stream=self.audio.chunks(wav)
        def run(count,expected):
            for _ in range(count):
                frame=np.frombuffer(next(stream),'<i2').reshape(-1,2)
                channels=tuple(np.any(frame,axis=0))
                self.assertFalse(all(channels))
            self.assertEqual(channels,expected)
        left,right,silent=(True,False),(False,True),(False,False)
        with patch('game_audio.np.memmap',return_value=np.vstack(data)),patch('game_audio.json.loads',return_value=bank):
            self.audio.scene=('menu',0,0)
            run(9,left)
            self.audio.scene=('ii_vault',0,0)
            run(10,right)
            for mode in [2,0,2,0]:
                self.audio.scene=('ii_vault',mode,0)
                run(10,left if mode else right)
            self.audio.cue('沿阶上行',.18)
            run(6,silent)
            run(6,left)
            self.audio.cue('取得神器')
            self.audio.scene=('ii_vault',2,0)
            run(10,right)
            run(14,left)
            self.audio.combat.volume=0
            run(8,silent)
            self.audio.cue('点击')
            run(1,left)

    def test_real_score(self):
        with wave.open(str(TRACK),'rb') as wav:
            stream=self.audio.chunks(wav)
            data=np.memmap(TRACK.with_name('game.pcm'),mode='r',dtype='<i2').reshape(-1,2)
            clock=0
            for mode in (0,1,2,3,4,5,6,0):
                self.audio.scene=('ii_vault',mode,time.monotonic())
                (key,amount),=layers(self.audio.scene,time.monotonic()).items()
                offset,size=self.bank[key][0][:2]
                peak=0
                for i in range(30):
                    frame=np.frombuffer(next(stream),'<i2').reshape(-1,2)
                    if i>=14:
                        start=offset+clock%size
                        raw=data[start:start+FRAMES]*(.86*amount)
                        mask=np.abs(raw)<30000
                        np.testing.assert_array_equal(frame[mask],raw[mask].astype('<i2'))
                        peak=max(peak,np.abs(frame).max())
                    clock+=FRAMES
                self.assertGreater(peak,0,key)
