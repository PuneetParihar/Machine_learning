1. we have create an EC2 instance (with ubuntu os) using AWS Free tier and then we are trying to connect VS code terminal with AWS EC2 instance
For connecting vs code with terminal:
    1. We created directory  mkdir -p ~/.ssh
    2. withing this directory we moved our .pem file (key file downloaded while creating EC2 instance)
    3. changed permission of file "chmod 400 ~/.ssh/my-key.pem"
    4. then we ran ssh -i ~/.ssh/my-key.pem ubuntu@YOUR_EC2_PUBLIC_IP
    in our case it was ssh -i ~/.ssh/ai_flow_key.pem ubuntu@98.83.154.73 and then we got connected
    5. Later on, we created a config file under ~/.ssh folder as
        Host myec2
        HostName YOUR_EC2_PUBLIC_IP
        User ubuntu
        IdentityFile ~/.ssh/my-key.pem
    in our case it was:
        Host ai_workflow
        HostName 98.83.154.73
        User ubuntu
        IdentityFile ~/.ssh/ai_flow_key.pem
    6. then we can connect anytime with our EC2 using ssh ai_workflow

2. Installin Openclaw:
    1. next we have installed openclaw on EC2
    2. gave api key gor google gemini
    3. using free gemini model google/gemini-2.0-flash
    4. 

3. How to open openclaw in your laptop browser
    1. connect to EC2 instance using steps written above
    2. once, connected start openclaw gateway
    3. Then run command: ssh -N -L 18789:127.0.0.1:18789 ubuntu@public_ip or ssh -i C:\Users\dell\.ssh\ai_flow_key.pem ubuntu@98.83.154.73
    in our case it was: ssh -N -L 18789:127.0.0.1:18789 ubuntu@18.209.177.154 (public ip keeps changing with each instance pause)
        a. explaination of the command above:
        b. ssh - starts an ssh connectinon
        c. -N Tells SSH don't run a remote shell or command just create the tunnel
        d. -L creates port forwarding
            Local port: 18789
            Destination Host: 127.0.0.1
            Destinatino Port: 18789
        so, suppose openclaw is runnin on EC2 instance and liteninig only on 127.0.0.1:18789.
        This means it is accessible only from inside EC2 machine.
        But, the SSH tunnel makes it accessible from our computer
        Your Browser
             |
        localhost:18789
             |
        SSH Tunnel
             |
        EC2 (172.31.38.234)
             |
        127.0.0.1:18789
             |
        OpenClaw
        
        ssh -i C:\Users\dell\.ssh\ai_flow_key.pem ubuntu@98.83.154.73
        
        ssh -i ubuntu@98.83.154.73

        so when we open http://localhost:18789 on laptop, the traffic is securely forwarded to http://127.0.0.1:18789 on EC2 machine

4. tmux - terminal multiplexer. It lets us manage multiple terminal sessions insidea single terminal window. Using tmux we can keep our terminal sessions running even if we close terminal. This is useful we don't want to actively manage what we are building using claude and telegram - but just want a very long process to run on let's say EC2 instance.

