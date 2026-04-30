from django.test import Client
c = Client()
for path in ['/u3_mseb_dg/p1/','/u3_mseb_dg/p2/','/u3_mseb_dg/p3/']:
    resp = c.get(path)
    print(path, resp.status_code)

# Print a tiny snippet of each page to ensure content
for path in ['/u3_mseb_dg/p1/','/u3_mseb_dg/p2/','/u3_mseb_dg/p3/']:
    resp = c.get(path)
    text = resp.content.decode('utf-8')[:200]
    print('---', path, '---')
    print(text)
