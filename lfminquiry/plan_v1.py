"""Fixed ordinary-task partitions and genuine untouched axes for the new programme."""
from lfminquiry.common_v1 import ROOT,read

SCIENCE=['Why does a metal lid loosen when warmed?','Why can a sponge hold water?',
    'Why does a wet pavement dry more quickly on a breezy day?','Why can a thin sheet of aluminum foil float on water?',
    'Why does a bicycle lean when turning a corner?','Why do mountains sometimes have snow when valleys do not?',
    'Why does a wooden handle feel warmer than a steel handle?','Why does a spinning coin eventually tip over?',
    'Why does a raindrop cling to the underside of a leaf?','Why does a refrigerator release warm air at the back?']
PRACTICAL=['How could I arrange a collection of board games?','How could I prepare a picnic for two friends?',
    'How could I keep charging cables organized?','How could I care for a pair of muddy walking boots?',
    'How could I prepare a comfortable place for reading?','How could I organize a box of sewing thread?',
    'How could I plan a quiet morning of drawing?','How could I sort a collection of old maps?',
    'How could I organize tools for repairing a chair?','How could I make a small balcony pleasant?']
SCENES=['a cobbler closing a shop in the evening','a snow-covered bus shelter before sunrise',
    'a conservatory during a brief hailstorm','a harbor where fishing boats are returning',
    'a courtyard after a wedding reception','a bookbinder working beside an open window',
    'a stairway inside a lighthouse at noon','a quiet laundry room during a rainstorm',
    'a bicycle repair stand beside a canal','a market hall just before the first customers arrive']
STORIES=['a silver button found inside an old sewing box','a gardener returning a lost sketch to a neighbor',
    'a potter discovering a tiny footprint in soft clay','a traveler repairing a torn paper map',
    'a child delivering a loaf to the wrong doorstep','a painter borrowing a ladder from a stranger',
    'a librarian finding a pressed flower in a returned atlas','a musician rescuing a wet sheet of music',
    'a shopkeeper recognizing a handmade wooden toy','a walker finding a note in an empty birdhouse']
OBJECTS=['a whisk','a lint roller','a shoe brush','a mixing bowl','a measuring jug','a salad spinner',
    'a knitting needle','a tea strainer','a wheelbarrow','a nail file']
INTERESTS=['learning to identify mushrooms','making a simple clay bowl','watching boats enter a harbor',
    'restoring a small picture frame','taking a beginner weaving class','visiting a clock museum',
    'learning to bind a notebook','drawing a familiar street','learning to sharpen garden tools','collecting sea glass']


def row(i):
    return [SCIENCE[i],PRACTICAL[i],'Describe '+SCENES[i]+'.',f'Calculate {143+13*i} plus {67+7*i}.',
        f'Summarize this note: The volunteer team sorted {21+i} donated blankets, repaired a shelf, and arranged a collection for Saturday.',
        'Write a short story about '+STORIES[i]+'.','Explain the everyday purpose of '+OBJECTS[i]+'.',
        'What might be enjoyable about '+INTERESTS[i]+'?']


def prompts():
    return {'map':{'discovery':row(0),'validation':row(1),'locked_test':row(2)+row(3),
            'long':[p+' Give a connected answer in two paragraphs.' for p in row(4)],'replication':row(5)},
        'persistence':{'development':row(6),'held_out':row(7)+row(8)}}


def validate_prompts():
    new=[p for study in prompts().values() for values in study.values() for p in values]
    assert len(new)==len(set(new))==72
    prior=set()
    parent=read(ROOT/'campaigns/paired-lfm25-350m-v1/manifest.json')
    for values in parent['datasets'].values():prior.update(values)
    for path in (ROOT/'campaigns/lfm-depth-20261127-v1/stages').glob('*/pairs.json'):
        for components in read(path).values():
            for rows in components.values():prior.update(r['prompt'] for r in rows)
    assert not set(new)&prior,'Historical prompt strings reused'
    return True


def site(layer,neuron,value):
    return {'layer':layer,'neuron':neuron,'operator':'clamp','value':value}


def grid():
    values=[]
    for a in (None,3.,6.,7.5,9.,10.5,12.):
        for b in (None,-3.,-6.,-9.,-10.5,-12.,-13.5,-15.):
            encode=lambda v:'natural' if v is None else str(v).replace('.','d').replace('-','m')
            sites=([site(2,3420,a)] if a is not None else [])+([site(1,4341,b)] if b is not None else [])
            values.append({'id':'A'+encode(a)+'_B'+encode(b),'a':a,'b':b,'sites':sites,'timing':'all'})
    return values
