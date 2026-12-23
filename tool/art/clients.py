"""Adult clients. Geometry in px on the 1080x1440 canvas."""
def _c(id, name, skin, shade, hair, iris, lip, **k):
    d = dict(jaw=212, chin=84, len=0, eyeh=36, tilt=6, lash=4, brow=17, arch=16, nose=40, mouth=88, ulip=27, llip=40, age=0)
    d.update(id=id, name=name, skin=skin, shade=shade, hair=hair, iris=iris, lip=lip, **k)
    return d

CLIENTS = [
    _c('mira', 'Mira', '#e9b592', '#a3553c', '#8a4b2c', '#7a4a26', '#c46f6b'),
    _c('zoya', 'Zoya', '#c98d64', '#7c3a24', '#4a2a20', '#4b2a18', '#a8524e', jaw=206, eyeh=39, tilt=9, ulip=29, llip=43, brow=20),
    _c('amara', 'Amara', '#8a5438', '#3f1a12', '#3a2422', '#3c2015', '#8c4240', jaw=216, nose=47, mouth=94, ulip=34, llip=49, tilt=8, arch=19),
    _c('daniel', 'Daniel', '#dea683', '#93503a', '#6b4630', '#5d7a63', '#b5716a', jaw=234, chin=112, len=12, eyeh=30, tilt=2, lash=-2, brow=27, arch=8, nose=44, mouth=86, ulip=20, llip=31, stubble=True),
    _c('hana', 'Hana', '#f0c6a4', '#b06a4c', '#3d3034', '#39241c', '#cf7d78', jaw=208, chin=78, eyeh=30, tilt=10, nose=38, mouth=80, ulip=25, llip=36, arch=10),
    _c('rosa', 'Rosa', '#dba27e', '#94492f', '#b7aaa6', '#6a5238', '#b9686a', jaw=218, chin=92, eyeh=32, tilt=1, age=.8, brow=14, ulip=22, llip=34),
    _c('omar', 'Omar', '#b27850', '#64301d', '#33241f', '#46291a', '#97564e', jaw=236, chin=116, len=14, eyeh=31, tilt=3, lash=0, brow=30, arch=9, nose=47, mouth=90, ulip=22, llip=34, stubble=True),
    _c('freya', 'Freya', '#f3cdb4', '#bd7058', '#e0b070', '#5c86a0', '#d58580', jaw=204, chin=76, eyeh=38, tilt=5, nose=36, mouth=82, brow=15),
    _c('nia', 'Nia', '#6d3f2b', '#2c110c', '#4c2f2a', '#331a12', '#7f3a3c', jaw=210, chin=88, nose=49, mouth=96, ulip=36, llip=50, eyeh=38, tilt=9, brow=19),
    _c('kai', 'Kai', '#cf9a72', '#81432d', '#3a3036', '#41281c', '#ad6a62', jaw=226, chin=102, len=6, eyeh=29, tilt=7, lash=-1, brow=25, arch=8, nose=43, mouth=84, ulip=22, llip=33),
]
BY_ID = {c['id']: c for c in CLIENTS}
