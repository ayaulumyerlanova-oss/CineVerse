from db import query
email=input('Email of registered test user: ').strip().lower()
u=query("UPDATE users SET role='admin' WHERE email=%s RETURNING email",(email,),True)
print('Admin assigned.' if u else 'Register on the site first.')
