# Kubernetes in Practice
## Building and understanding a two-node CI/CD platform

A guided technical reading of the Debian and openSUSE infrastructure

December 2026 · Reference implementation

This book-like companion explores a concrete Kubernetes installation rather than treating Kubernetes as an abstract collection of commands. Our example is a self-hosted continuous integration and delivery system distributed across two modest virtual machines. The same application will lead us through the operating system, the network, the Kubernetes API, scheduling, storage, security, image construction and GitOps.

The examples refer to the observed installation as of 1 December 2026. They are explanatory excerpts, not a complete executable installation sequence. The accompanying *Unified K3s Installation from Scratch* guide supplies the full procedures. The architecture and the tested delivery path are real; where settings are reconstructed, recommended or not yet verified, the text says so. No live server audit has been performed for this document.

# Reading map

**Part I — The cluster**

1. From two Linux machines to one Kubernetes system
2. The API, desired state and reconciliation
3. The network beneath Kubernetes
4. Scheduling workloads where they belong

**Part II — The platform**

5. Pods, Services, ingress and certificates
6. Persistent storage and the private registry
7. Jenkins and the life of a build agent
8. Building containers without a privileged daemon

**Part III — Delivering software**

9. From application source to an OCI image
10. GitOps and the second reconciliation loop
11. Following a release through the whole platform
12. Operating, diagnosing and rebuilding the system

A note on the examples: `debian` denotes the control-plane node, `infrastructure` denotes the openSUSE node, and `kubectl` commands are issued on Debian with its administrative kubeconfig (shown as `sudo kubectl`). Host addresses, paths and names are included when they help explain a mechanism; credentials are never included. The precise software versions are a recorded reference, not a recommendation to install them without checking support.

# 1. From two Linux machines to one Kubernetes system

Imagine that we have two Linux servers, each with approximately four gigabytes of memory and sixty gigabytes of disk. One runs Debian 13 and the other openSUSE Leap 16.1. We could install a web server, a build server and a deployment script directly on their operating systems. That would work, but the identity of every service would be coupled to a particular machine, and the process of replacing an application would have to be implemented independently for each service.

Kubernetes introduces another way to organize these machines. Rather than treating a server as the unit of application deployment, we describe the workload we want and let a control plane determine how to run it. The servers do not cease to be Linux machines: they still provide processes, memory, filesystems, routing and security enforcement. Kubernetes coordinates those facilities across a set of nodes.

In our installation, Debian runs the K3s server. K3s packages the essential Kubernetes control-plane components together with a container runtime and several commonly required add-ons. The API server accepts requests; the scheduler chooses a node for newly created Pods; controllers continually compare declared state with observed state. The single-server K3s datastore is SQLite in this implementation. It records Kubernetes objects, not the contents of Jenkins home or the registry's image layers.

openSUSE runs K3s in agent mode. Its kubelet receives workloads assigned to the node and asks containerd to start containers. Debian also runs a kubelet and containerd, so it can execute application workloads while hosting the control plane. Both nodes were observed running `v1.37.2+k3s1`; Debian reported containerd `2.3.7-k3s1`. A fresh installation should select mutually compatible releases and check their support status.

```
               One Kubernetes API
                  Debian server
              /                   \
     Debian kubelet          openSUSE kubelet
     production Pods         Jenkins / CI Pods
     containerd              containerd
     Linux kernel            Linux kernel
```

The important distinction is between the cluster and its nodes. There is only one API, one set of Kubernetes objects and one scheduling domain. Adding openSUSE as an agent does not add a second independent API or replicate the datastore. In the earlier experiment each host was a separate K3s server; that arrangement is historical, not a requirement for rebuilding the current platform.

The distribution of responsibilities is intentional. Debian serves existing websites, Traefik, cert-manager, the OCI registry and Argo CD. openSUSE provides Jenkins and the build environment whose SELinux and namespace configuration was tailored to rootless BuildKit. A failure in the CI workload need not immediately stop an existing web process, but the machines still share a control plane and trust boundary. There is no control-plane high availability.

# 2. The API, desired state and reconciliation

When we run `kubectl`, we are not normally asking the local operating system to start a container. We are sending an authenticated request to the Kubernetes API. The API validates the request and stores the resulting object. Other components watch for changes and perform the actions needed to bring the system into the requested state. This separation between declaration and execution is central to understanding the platform.

Consider the Nginx application used throughout this guide. A Deployment declares that one replica of a particular container should exist. A Deployment controller manages a ReplicaSet, and the ReplicaSet controller creates a Pod when the desired count exceeds the observed count. The scheduler chooses a suitable node, and the kubelet on that node starts the container through containerd. If the Pod disappears, the controllers can create a replacement. The replacement has a new identity; it is not simply the same Linux process restarted by an administrator.

```
kubectl / Argo CD --> API --> persisted desired state
                               |
                     Deployment controller
                               |
                         ReplicaSet / Pod
                               |
                      scheduler --> kubelet
                               |
                           containerd
```

This chain explains why a Deployment can exist even while its Pod is Pending, or why a Pod can be scheduled but fail to start. Each stage has its own responsibility and reports its own status. A useful first diagnostic is to ask how far an object progressed, rather than treating every failure as a Kubernetes failure in general.

On Debian, the K3s service owns the server process. Its configuration is read from `/etc/rancher/k3s/config.yaml` and the supported drop-in directory. The administrator kubeconfig is `/etc/rancher/k3s/k3s.yaml`. On openSUSE, `k3s-agent.service` owns the worker process; it authenticates to the server with a registration token. A worker's registration does not provide an administrator kubeconfig.

```bash
# Debian: interrogate the shared API
sudo kubectl get nodes -o wide
sudo kubectl get deployments -A
sudo kubectl get pods -A -o wide
# openSUSE: inspect the local worker service
sudo systemctl status k3s-agent --no-pager
```

During the migration, commands issued on openSUSE tried to contact `localhost:8080` and failed. The worker itself was already Ready. The error was caused by the absence of client configuration after its old server was removed. It illustrated a valuable distinction: a successful node registration does not imply that a local command-line client has credentials to access the cluster. Administration was moved to Debian; remote administration would require a properly scoped kubeconfig, not a new control plane.

Kubernetes objects are also organized into namespaces. In this system, `jenkins`, `registry`, `argocd`, `cert-manager` and `gitops-demo` separate management concerns. A namespace provides naming and policy scope, not a complete security boundary on its own. Node objects and PersistentVolumes, by contrast, are cluster-scoped. An image pull Secret in `gitops-demo` cannot automatically be referenced by a Pod in `jenkins`.

# 3. The network beneath Kubernetes

Before Kubernetes can connect Pods on different nodes, the Linux hosts need a reliable path to each other. The two VPSs are on separate public networks. Exposing the Kubernetes API and overlay networking directly on the public internet would unnecessarily enlarge the attack surface. We therefore place a private WireGuard interface, `wg0`, on each server.

WireGuard gives Debian the address `10.200.0.1/30` and openSUSE `10.200.0.2/30`. Each peer has its own private key, knows the other peer's public key and routes only the other tunnel address through the peer's AllowedIPs (`/32`). The outer WireGuard datagrams travel over UDP 51820 between the public addresses. The private keys are host configuration, not Kubernetes Secrets to be checked into Git.

The tunnel by itself does not allocate addresses to Pods. That is the responsibility of the Kubernetes network implementation. The installation uses Flannel in VXLAN mode, with `flannel-iface: wg0` on both nodes. Flannel assigns node-specific Pod subnets within `10.42.0.0/16`; Debian's observed Pods use `10.42.0.x`, and openSUSE's use `10.42.1.x`. Services use a separate virtual range, `10.43.0.0/16`. These address spaces must not overlap the tunnel or other routed networks.

```
[Pod on Debian]                   [Pod on openSUSE]
  10.42.0.x                            10.42.1.x
      |                                    |
  CNI bridge                           CNI bridge
      |                                    |
  Flannel VXLAN  <-- UDP 8472 -->  Flannel VXLAN
      |                                    |
 wg0 10.200.0.1  <== WireGuard ==> wg0 10.200.0.2
      |          public network            |
```

When a packet must cross nodes, Flannel encapsulates it in VXLAN; the outer VXLAN traffic is itself carried through the WireGuard tunnel. The two encapsulations consume space in each network frame. The reference system observed a Pod MTU of 1370 on Debian. This is a consequence to measure, not a universal constant to impose on every new installation. Packet size failures can appear even when a small ICMP ping succeeds.

The relevant K3s settings make the transport explicit. The following is an excerpt of the clean-install design, not a verbatim export of the running server.

```yaml
# Debian — /etc/rancher/k3s/config.yaml
node-name: debian
node-ip: 10.200.0.1
flannel-backend: vxlan
flannel-iface: wg0
cluster-cidr: 10.42.0.0/16
service-cidr: 10.43.0.0/16
tls-san:
  - 10.200.0.1
```

`node-ip` advertises the private node address, `flannel-iface` selects the interface used by the overlay, and `tls-san` permits API clients to validate the server certificate when connecting to the tunnel address. The original server also included the public address in its SAN list. During migration, restarting the server alone did not replace its previously generated serving certificate; regeneration was required. A fresh installation should establish the correct SAN before the first startup.

## Firewalls and startup ordering

Debian uses UFW; openSUSE uses firewalld. Both permit UDP 51820 from the other peer. The private path must permit TCP 6443 to Debian for the API, UDP 8472 between nodes for VXLAN, and TCP 10250 as required for kubelet access and metrics. Public exposure of those Kubernetes ports is not required. The openSUSE `k3s-wireguard` zone binds `wg0` and permits 8472/udp and 10250/tcp. The recorded trusted zone also permits the shared Pod and Service CIDRs. Old independent-cluster ranges were retained during migration; they are unnecessary in a clean installation. Broad source-based rules need a separate anti-spoofing and forwarding review.

WireGuard is a prerequisite for the agent connection, so a systemd drop-in on openSUSE declares `Requires=wg-quick@wg0.service` and `After=wg-quick@wg0.service`. A clean Debian build should use analogous ordering. These directives tell systemd to start the tunnel before K3s; they do not guarantee that a remote peer is reachable. The operator can inspect `sudo wg show`, `ip route`, firewall state and actual traffic without exposing private keys. Provider firewall rules are an independent protection layer, particularly where Kubernetes host-port DNAT interacts with host filtering.

# 4. Scheduling workloads where they belong

A node being Ready means that it is available to Kubernetes, not that every workload should be placed on it. Our two hosts have deliberately different responsibilities. Running a CPU-intensive image build on the same node that serves production traffic would compete for memory, CPU and disk. We use scheduling constraints to express this distinction.

The Debian node carries `workload=production`. openSUSE carries `workload=ci` and a taint, `dedicated=ci:NoSchedule`. A label is a property of a node that a Pod can select. A taint repels Pods that do not tolerate it. The two mechanisms work together: a CI Pod selects the CI node and also tolerates the taint. A toleration alone is permission, not a placement instruction.

```yaml
# Pod spec for Jenkins and its build agents
nodeSelector:
  workload: ci
tolerations:
  - key: dedicated
    operator: Equal
    value: ci
    effect: NoSchedule
```

These fields belong under a Pod's `spec`. For a Deployment or StatefulSet they belong under `spec.template.spec`. In a Jenkinsfile they are YAML embedded inside the Groovy Kubernetes agent definition. Placing raw YAML at the top of a Groovy pipeline produces a parser error before any Pod is created, as occurred during the migration. Understanding the object hierarchy and the language in which it is embedded matters just as much as knowing the correct key names.

The openSUSE agent configuration establishes the node identity and scheduling policy at registration:

```yaml
server: https://10.200.0.1:6443
node-name: infrastructure
node-ip: 10.200.0.2
flannel-iface: wg0
selinux: true
node-label:
  - workload=ci
node-taint:
  - dedicated=ci:NoSchedule
# token-file refers to a protected registration credential
```

Ordinary application Pods have a selector for `workload: production`. Argo CD and the registry are pinned to Debian by node selection in their recorded configuration. Local persistent storage may introduce an additional requirement: the Pod must be able to reach the node on which its volume resides. The scheduler considers such constraints and resource requests before assigning a Pod.

Another component needs special attention: K3s ServiceLB. Its host-port Pods may be eligible for nodes even when normal application Pods are not. Labeling Debian with `svccontroller.k3s.cattle.io/enablelb=true` activates the ServiceLB node allow-list mechanism. In a clean deployment, only Debian should receive this label, and actual ServiceLB Pod placement should be checked. Tainting openSUSE does not by itself establish public-ingress isolation. The recorded final ServiceLB placement is not independently inventoried.

```bash
sudo kubectl get nodes -L workload
sudo kubectl describe node infrastructure
sudo kubectl get pods -A -o wide
```

Finally, the resource requests attached to Pods influence scheduling; limits constrain runtime consumption. Jenkins has a memory limit of 1280 MiB and a request of 512 MiB in its reference values. The build agent and BuildKit container have their own budgets. A node label is not a security boundary, a taint is not an access control mechanism, and a memory limit does not create additional physical memory. We still need authorization controls and resource monitoring.

# 5. Pods, Services, ingress and certificates

Suppose that Jenkins is running in a Pod on openSUSE. An application accessing Jenkins should not have to know the Pod's current IP address. Pods are disposable, and a controller can replace a Pod with another that has a different IP. Kubernetes solves this problem with a Service, which supplies a stable virtual address and DNS name for a changing collection of endpoints.

A typical Service selects Pods using labels. The `nginx-demo` Service selects `app: nginx-demo` and maps Service port 80 to container port 80. EndpointSlices identify the current endpoints. The Service's virtual IP is implemented by the cluster networking dataplane; it is not a separate Nginx process. CoreDNS translates a Service name into a cluster-local address, such as `nginx-demo.gitops-demo.svc.cluster.local`.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: nginx-demo
spec:
  selector:
    app: nginx-demo
  ports:
    - port: 80
      targetPort: 80
  type: ClusterIP
```

This Service is intentionally internal. To expose a web application publicly we use an Ingress resource and an ingress controller. K3s includes Traefik in the reference setup. An Ingress is a declaration that requests for a hostname and path should be routed to a Service; Traefik implements that declaration. It can route to a Pod on another node because the two nodes share the Kubernetes network.

The public hostname `jenkins.industrialisasi.com` points to Debian. Traefik accepts the HTTPS connection, selects the route for Jenkins and proxies traffic toward its Service and endpoint on openSUSE. The browser does not connect directly to the worker or need a route to the Jenkins Pod IP. The observed Jenkins Pod was `10.42.1.5` immediately after restoration; a later replacement had a different IP. Neither address belongs in a permanent public DNS record.

```
Browser --> public DNS --> Debian :443
                             Traefik
                                |
                       Jenkins Service/endpoints
                                |
                         private cluster network
                                |
                         Jenkins Pod (openSUSE)
```

The Ingress also refers to a TLS Secret. cert-manager, installed once on Debian, watches certificate requests and obtains certificates from Let's Encrypt through the configured `ClusterIssuer`. The issuer uses ACME HTTP-01 with Traefik. For this mechanism to work, the public hostname must resolve correctly and the HTTP challenge path must be reachable on port 80. The certificate and key reside in a Secret in the same namespace as the Ingress. Traefik consumes that Secret for HTTPS termination.

The reference installation used `letsencrypt-prod` and `letsencrypt-staging` issuers. Testing with staging first helps avoid production issuance limits. The Jenkins ingress certificate was observed Ready. Readiness is evidence that cert-manager has issued the certificate; a separate HTTPS request checks whether the publicly reachable origin actually presents it.

```bash
sudo kubectl get ingress -A
sudo kubectl get certificates -A
sudo kubectl get endpointslices -n jenkins
```

Argo CD is another ingress-backed service. Its reference chart sets `server.insecure: true` because TLS terminates at Traefik and the upstream connection uses HTTP. This does not mean that all TLS validation is disabled. Ingress TLS, the internal application protocol and API-server TLS are separate concerns. If internal encryption is required as well, configure the upstream accordingly rather than treating an external certificate as encryption across every hop.

# 6. Persistent storage and the private registry

A container image contains the files needed to start a container. The writable layer of a running container, however, is not a reliable place to keep application data. If a Pod is replaced, its ordinary writable filesystem may disappear. A persistent volume allows the lifetime of data to differ from the lifetime of the Pod using it.

K3s supplies local-path storage in the reference cluster. A PersistentVolumeClaim (PVC) requests storage; a PersistentVolume (PV) represents the provisioned storage. Local-path storage creates a node-local directory, and the provisioned volume has node affinity. With a WaitForFirstConsumer storage class, a new claim can be provisioned on the node chosen for its first consuming Pod. This is why the Jenkins node selector matters even before the controller starts.

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: registry-data
  namespace: registry
spec:
  accessModes:
    - ReadWriteOnce
  storageClassName: local-path
  resources:
    requests:
      storage: 20Gi
```

The private registry has a 20 GiB claim on Debian. Jenkins has a 10 GiB claim on openSUSE. Those values are storage requests, not necessarily enforced filesystem quotas. The data remains on its corresponding node. If openSUSE fails permanently, the scheduler cannot manufacture a copy of Jenkins home on Debian. Backups are therefore essential even in a multi-node cluster.

The registry is a Distribution OCI registry. It stores image manifests and the content-addressed blobs referenced by them. A manifest describes an image, including references to its configuration and filesystem layers. Tags such as `9` or a Git commit SHA are names that resolve to a manifest; a digest identifies the actual content. Tags can be overwritten unless an independent mechanism prevents it. A SHA-shaped tag is traceable, not intrinsically immutable.

The registry listens internally on port 5000, behind a ClusterIP Service and a Traefik HTTPS Ingress. A bcrypt `htpasswd` file provides basic authentication, and the registry requires its own persistent HTTP secret for upload coordination. The storage volume holds registry data; separate Kubernetes Secrets supply authentication and configuration. TLS prevents the Basic credential from being sent in cleartext over the public connection.

The two consumers of the registry use different mechanisms. Jenkins binds a username/password credential while publishing an image. Kubernetes uses an image pull Secret of type `kubernetes.io/dockerconfigjson`, stored in the application's namespace. Kubelet passes the matching credentials to containerd when it pulls an image; Argo CD does not pull the image itself. In the demo both credentials used the registry administrator account, which is functional but not a production authorization design. Distribution's basic authentication alone does not implement fine-grained per-repository read/write policies.

A useful inspection command is `sudo kubectl get pv,pvc -A`. It reveals the binding, but not whether the data is recoverable from a disaster. In the migration, Jenkins home was archived after stopping its controller, restored onto a new worker-local volume, and observed at approximately 218 MiB before Jenkins started successfully. Its encryption keys were part of the data that had to be preserved. A fresh installation creates new state instead of reusing historical PVC identifiers.

# 7. Jenkins and the life of a build agent

Continuous integration is concerned with transforming a source revision into a tested, publishable artifact. Jenkins orchestrates that work. In the reference installation the controller is itself a Kubernetes workload on openSUSE, installed using the Jenkins Helm chart (recorded version 5.13.5). Helm renders Kubernetes manifests from chart templates and values, tracks the release, and allows controlled upgrades. Helm is not a replacement for the Kubernetes API; its installation produces ordinary Kubernetes objects.

The controller is configured with no local executors (`numExecutors: 0`). This prevents application builds from running directly in the long-lived Jenkins controller process. Instead, the Kubernetes plugin requests a temporary agent Pod from the API when a pipeline needs an executor. This Pod contains an inbound Jenkins agent, conventionally called `jnlp`, and a separate BuildKit container. The agent communicates with the controller while the build container executes the image construction commands. The containers share the workspace volume supplied by the plugin.

```yaml
# Selected Jenkins Helm values
controller:
  numExecutors: 0
  javaOpts: -Xms256m -Xmx768m
  resources:
    requests: {cpu: 200m, memory: 512Mi}
    limits: {cpu: '2', memory: 1280Mi}
  nodeSelector:
    workload: ci
agent:
  containerCap: 1
persistence:
  enabled: true
  size: 10Gi
  storageClass: local-path
```

The excerpt omits tolerations and ingress values for clarity; the complete chart configuration includes them. The controller heap is limited independently of the container's total memory budget because the JVM also consumes memory outside the heap. The cap of one agent limits build concurrency, and `disableConcurrentBuilds()` prevents overlapping runs of the same pipeline. These constraints were particularly important for the small worker and its fixed SELinux label workaround.

The Jenkins controller has Kubernetes permissions to create agent Pods. The agent's application containers do not need an API token merely to checkout code and push an image, so their pod specification sets `automountServiceAccountToken: false`. That does not remove the controller's own permission to create Pods. The effective RBAC and trust placed in pipeline authors must still be audited.

When a build ends, the agent is discarded. The workspace and BuildKit's `emptyDir` are temporary; the published artifact lives in the registry. Jenkins configuration, job metadata and encrypted credentials are retained in Jenkins home. The Helm chart creates an administrator Secret and can apply Configuration as Code on startup. During restoration, the recreated Secret provided a different administrator password. The controller was healthy even though login with the former password failed. This is a case where application data, configuration and Kubernetes Secrets have different lifetimes.

On Debian we can observe the agent without logging into the worker:

```bash
sudo kubectl get pods -n jenkins -o wide -w
sudo kubectl logs -n jenkins jenkins-0 -c jenkins --tail=50
```

A Ready controller is only the beginning. The actual test of CI is a build that creates an agent, runs its stages, publishes a new artifact and leaves a verifiable image reference. A successful trivial test stage is not proof that BuildKit ran.

# 8. Building containers without a privileged daemon

Building container images requires constructing filesystems, running commands in isolated environments and producing image layers. Traditional Docker-based CI often gives the build job access to the host Docker socket. Such access can effectively grant control over the host. In our installation the builder is rootless BuildKit, not a privileged Docker-in-Docker container and not a client of the host Docker daemon.

Rootless operation is enabled by Linux user namespaces. A process can have user ID 0 in a namespace without being UID 0 in the host's initial user namespace. Kubernetes adds a Pod-level user namespace when `hostUsers: false` is requested. The reference openSUSE kubelet is configured to allocate 262144 IDs per Pod, providing the mapping space needed by the builder's nested namespaces. The build process itself runs as UID 1000. The kernel and filesystem need to support the relevant user-namespace and idmapped mount features; XFS was observed on the reference worker.

```yaml
# openSUSE: kubelet.conf.d/90-userns.conf
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
userNamespaces:
  idsPerPod: 262144
```

Namespaces are one layer of isolation, not a complete solution. SELinux controls access according to mandatory policy and labels, independently of ordinary Unix file permissions. The working configuration uses the `container_userns_t` domain with SELinux enforcing. Seccomp filters system calls. BuildKit needs operations such as namespace creation and mounts that are restricted by conventional container policies, so the reference installation derives a local seccomp profile from its container runtime's default and adds narrowly reviewed allowances. The exact JSON was not captured in the documents and must be recovered from the working node or its backup, not invented.

```yaml
# Selected build agent Pod settings
spec:
  hostUsers: false
  automountServiceAccountToken: false
  securityContext:
    runAsUser: 1000
    runAsGroup: 1000
    runAsNonRoot: true
    fsGroup: 1000
    seccompProfile:
      type: RuntimeDefault
    seLinuxOptions:
      type: container_userns_t
      level: "s0:c101,c987"
```

The fixed MCS category pair is a single-trusted-build workaround. It is not a scalable multi-tenant security policy; before allowing parallel or untrusted builds, replace it with a validated scheme for unique labels. The BuildKit-specific container overrides the seccomp setting to `Localhost`, with `localhostProfile: profiles/buildkit-v3.json`, and sets `procMount: Unmasked`. Its image is `moby/buildkit:v0.35.1-rootless`, and `BUILDKITD_FLAGS` selects `--oci-worker-snapshotter=native`. The JNLP container retains RuntimeDefault, drops capabilities and disallows privilege escalation. The BuildKit process sandbox stays enabled. The unmasked proc mount and custom syscalls are real security exceptions; neither should be applied to general workloads.

The profile is stored under `/var/lib/kubelet/seccomp/profiles/` on openSUSE. The kubelet drop-in is under `/var/lib/rancher/k3s/agent/etc/kubelet.conf.d/`. Kubernetes can reference these host files, but it does not distribute or reconstruct them. That is why rebuilding the worker requires configuration outside the API as well as inside it.

The pipeline checks UID and the `/proc/self/uid_map` and `gid_map` mappings, inspects `/proc/self/attr/current` for the SELinux domain, and confirms seccomp filtering is active using `/proc/self/status`. These tests establish important preconditions, but cannot prove that every possible build is safe. The builder remains a trusted-code environment. Kernel updates, runtime changes and policy updates require renewed verification.

# 9. From application source to an OCI image

The example application is deliberately small. It consists of an HTML page and a Dockerfile. Its purpose is not to teach web development but to make the delivery mechanism observable. When the page changes from one version to another, we can trace the change through source control, a container build and the deployed service.

```dockerfile
FROM nginx:alpine
COPY index.html /usr/share/nginx/html/index.html
EXPOSE 80
```

The Dockerfile describes the image construction. The base image supplies Nginx and its dependencies; the COPY instruction inserts our page into its document root. `EXPOSE 80` is image metadata, not a firewall rule or Kubernetes Service. A floating base tag is sufficient for a demonstration, but a reproducible production build should pin the base image digest and deliberately update it when fixes are available.

The source repository is `nginx-demo-app`. It contains `index.html`, `Dockerfile` and `Jenkinsfile`. The Jenkinsfile is a program that orchestrates the pipeline; the Kubernetes pod template within it is a multiline YAML string. In the checkout stage, Jenkins runs `checkout scm` in the JNLP container and records `git rev-parse HEAD`. The builder then checks the security assumptions from Chapter 8 and validates that the expected source files exist.

The publication stage binds the Jenkins credential ID `registry-credentials`. It creates a temporary Docker authentication config, starts BuildKit through `buildctl-daemonless.sh`, and publishes the resulting image. The temporary credential directory is removed when the shell exits. The following excerpt shows the build invocation after the credential is configured; the full security and credential setup is in the installation guide.

```bash
buildctl-daemonless.sh build \
  --frontend dockerfile.v0 \
  --local context=. \
  --local dockerfile=. \
  --output "type=image,name=$REGISTRY/$IMAGE_NAME:$IMAGE_TAG,push=true"
```

The frontend interprets the Dockerfile. The local context provides the source files available to COPY and other build instructions. BuildKit solves the build and exports the resulting OCI image to the authenticated registry. It does not create a Kubernetes Deployment. That separation allows CI to produce artifacts without being authorized to modify production workloads directly.

In the recorded successful build, the registry API returned the following tag for the new image repository:

```
nginx-demo-app:
f2f66a99c0ff83ce9913d2bf54700173afdc0aa4
```

That full SHA is the source revision used for the tag. It makes the relationship between code and image inspectable, unlike a continuously replaced `latest` tag. For an immutable deployment reference, capture the actual image digest from BuildKit's metadata output or the registry and deploy by digest. The observed demonstration used a Git SHA tag, not a pinned digest. The fact that a fresh `nginx-demo-app` repository and tag appeared confirms that a new image was published after the migration.

# 10. GitOps and the second reconciliation loop

The image now exists in the registry, but Kubernetes has no reason to run it until its desired state changes. This distinction between producing an artifact and selecting an artifact for an environment is the basis of the delivery architecture.

The `gitops-demo` repository contains Kubernetes manifests, separately from the application source repository. The Deployment and Service live together in `manifests/deployment.yaml`. The Deployment's container image field is the release decision. Updating it in Git says which application version the cluster should run.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-demo
spec:
  replicas: 1
  selector:
    matchLabels: {app: nginx-demo}
  template:
    metadata:
      labels: {app: nginx-demo}
    spec:
      nodeSelector:
        workload: production
      imagePullSecrets:
        - name: registry-credentials
      containers:
        - name: nginx
          image: registry.industrialisasi.com/nginx-demo-app:f2f66a99c0ff83ce9913d2bf54700173afdc0aa4
          ports:
            - containerPort: 80
```

The original manifest also includes CPU and memory requests and limits. The selector matches labels on the Pod template; the node selector determines placement; the pull Secret allows kubelet to authenticate to the registry. A change to the Pod template results in a new ReplicaSet and rollout. The Service selector stays unchanged, so applications continue to use the same Service name while the underlying Pods change.

Argo CD provides another control loop above the Kubernetes controllers. Its repo-server obtains the Git contents and renders the desired manifests. The application controller compares those manifests to the live Kubernetes objects. When automatic sync is enabled, it can apply the new desired state. Kubernetes then carries out the actual Deployment rollout.

```yaml
# Selected Argo CD Application specification
spec:
  source:
    repoURL: https://github.com/adipginting/gitops-demo.git
    targetRevision: main
    path: manifests
  destination:
    server: https://kubernetes.default.svc
    namespace: gitops-demo
  syncPolicy:
    automated:
      prune: false
      selfHeal: true
```

Argo CD and its supporting components run on Debian. The destination points to the shared cluster's own API. There is no reason to register Debian as a remote cluster when Argo CD runs in that same cluster. The old remote service-account token and registration were artifacts of the independent-cluster experiment and should be retired once no longer needed; their revocation was not explicitly captured.

Automatic sync and self-heal have related but distinct roles. Sync applies Git's current declared state when it changes; self-heal allows Argo CD to correct live drift from that state. Prune is disabled in the demo, so removing a resource from Git does not automatically delete the live resource. For rollback, prefer a Git revert that restores a known-good image reference, rather than changing the live Deployment and fighting the reconciler.

`Synced` describes agreement with a particular Git revision. `Healthy` describes the observed condition of managed resources. Neither guarantees that the browser sees the intended HTML. In the reference test Argo CD was initially healthy at the old revision and served the default Nginx page. After GitHub received the new image reference, the controller reconciled commit `ee091c262eb4e8035901bbbf0d4d72475b8e7e1c`, and the Deployment image matched the new build. Checking the revision matters as much as checking the status label.

# 11. Following a release through the whole platform

At this point we can trace the life of a release. Begin on the local workstation, where an application author edits `index.html`, commits the change and pushes it to `nginx-demo-app`. A manually triggered Jenkins build retrieves that revision, creates a temporary CI Pod on openSUSE and validates the rootless environment. BuildKit assembles the image and publishes it over HTTPS to the registry on Debian. The image exists, but the running workload has not changed yet.

The operator then updates `gitops-demo/manifests/deployment.yaml` with the published image reference and pushes the GitOps commit. Argo CD discovers that change and applies the desired Deployment to the Kubernetes API. The Deployment controller generates a new ReplicaSet. The scheduler places its Pod on Debian because of the production node selector. Kubelet retrieves the image using the pull Secret and asks containerd to unpack it and start Nginx. The new Pod becomes a Service endpoint once it is ready.

```
Application Git  -->  Jenkins / BuildKit  -->  Registry
                                                |
            manual promotion of image reference |
                         v                      |
                   GitOps Git                   |
                         |                      |
                      Argo CD                   |
                         |                      |
                       K3s API                  |
                         |                      |
                   Deployment --> kubelet  <----+
                         |
                   Nginx Pod / Service
```

Notice that these arrows represent different kinds of data. Source code flows into the build; image content flows into the registry; a small image reference flows into Git; desired-state objects flow into the API; image content flows from the registry to the node. Argo CD does not transfer image blobs and the registry does not deploy workloads. Keeping the interfaces separate is what allows us to diagnose each stage independently.

The observed demonstration confirmed image publication, authenticated Kubernetes pulls, the new GitOps revision and a healthy Deployment with the correct image. The pull test reported a successful pull in 900 ms for the earlier `buildkit-demo:9` image. The application-specific Deployment was later observed using the Git SHA tag. A fresh HTTP response showing the custom HTML after this final rollout was requested but not captured in the conversation, so it remains an acceptance check rather than an established result.

```bash
# On Debian: verify desired state and actual rollout
sudo kubectl get applications -n argocd
sudo kubectl rollout status deployment/nginx-demo -n gitops-demo
sudo kubectl get pods -n gitops-demo -o wide
sudo kubectl port-forward -n gitops-demo svc/nginx-demo 8080:80
# Another terminal: curl http://localhost:8080/
```

The remaining automation is straightforward in concept, but changes the trust model. Jenkins would update the GitOps repository after a successful push, using a narrowly scoped credential. GitHub would notify Jenkins of application commits through a webhook. Those integrations were not yet demonstrated. A fine-grained token with Contents read/write permission only for the GitOps repository was proposed; creation and successful use were not verified. A production implementation should protect deployment branches, avoid builds triggered by its own promotion commits, prevent stale builds overwriting newer desired state, validate webhook signatures and require appropriate approval. A GitHub App or scoped deploy key may be preferable to a personal token, depending on the organization's policy.

# 12. Operating, diagnosing and rebuilding the system

The most effective way to operate the cluster is to reason about boundaries. When something fails, identify which interface has failed before changing the system. During the image pull test, Kubernetes reported HTTP 401 while resolving the image manifest. This was evidence of a registry authentication problem, not a failure of WireGuard or scheduling. The node reached the registry, received a response, and was denied. Testing the same credentials stored in the Kubernetes Secret directly reproduced the 401. A manually entered password returned 200 when the correct OCI Accept header was supplied. Updating the Secret and recreating the disposable test Pod resolved the failure. The earlier 404 from a plain HEAD request was media-type negotiation, not proof that the tag was missing.

A different symptom calls for a different layer of investigation. A Pending Pod may be unschedulable because of taints, selectors, insufficient resources or PV affinity. ImagePullBackOff directs us to events for authentication, DNS, TLS or image existence. A running container that returns the wrong page requires inspection of the deployed image, Service endpoints and Git revision. A healthy Argo CD application can still be healthy at yesterday's desired state. A controller that cannot start may have a broken volume, configuration or dependency.

```bash
# From Debian: inspect the layer at which progress stopped
sudo kubectl get nodes -o wide
sudo kubectl get pods -A -o wide
sudo kubectl get events -A --sort-by=.metadata.creationTimestamp
sudo kubectl get pv,pvc -A
sudo kubectl top nodes
# On the worker: systemd, kernel and security state
sudo systemctl status k3s-agent --no-pager
sudo getenforce
sudo wg show
```

The reference idle snapshot reported 392m CPU and 2280 MiB memory on Debian (9% and 58%), versus 51m CPU and 1726 MiB on openSUSE (1% and 44%). These numbers are not a capacity benchmark. BuildKit's native snapshotter consumes disk space and memory during builds, the registry grows as images are published, and Argo CD or certificate renewals can create bursts. The small worker's agent cap is a deliberate limit. Monitor CPU, memory, filesystem capacity, inodes and build latency before raising it.

To rebuild the platform, start with the Linux hosts and private transport, then establish one K3s server on Debian and join openSUSE as an agent. Set placement rules, install certificates and the registry, establish Jenkins and its reviewed BuildKit security profile, then install Argo CD and test a small application. This sequence is described in the separate installation guide. It avoids creating two independent clusters and later merging them.

To recover the *existing* system rather than create a new one, preserve the K3s datastore and server token, node configurations, WireGuard keys, TLS and application Secrets, Jenkins home including its encryption keys, and the registry volume. Use consistent SQLite backups or cold copies and quiesce stateful writers as needed. Store encrypted copies off both VPSs and test recovery. Git repositories preserve application and declared deployment configuration, not every runtime Secret or application file. The reference custom seccomp JSON, actual swap drop-in, full SELinux policy inventory, effective firewall rules and installed Helm values need direct host inspection for exact reconstruction.

Our installation illustrates why Kubernetes is best understood as a system of cooperating control loops layered over Linux. The control plane manages desired state, networking makes workloads reachable, storage protects data beyond a Pod lifetime, scheduling assigns work, and security settings restrict how that work executes. Jenkins and Argo CD are applications of those same mechanisms, not exceptions to them. The result is a useful small platform for learning and trusted deployments, not yet a highly available or hardened multi-tenant production service. The next step is to finish promotion and webhook automation, then improve backup testing, credential separation, unique SELinux labeling and observability.

# Further reading and companion documents

The explanations are original and use the recorded system as a worked example. The Kubernetes concepts are standard; the following upstream documentation provides authoritative details for version-specific behavior. Consult the matching release documentation before applying the examples.

Kubernetes — Cluster architecture: https://kubernetes.io/docs/concepts/architecture/

Kubernetes — Pods and workloads: https://kubernetes.io/docs/concepts/workloads/

Kubernetes — Namespaces: https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/

Kubernetes — Services: https://kubernetes.io/docs/concepts/services-networking/service/

Kubernetes — User namespaces: https://kubernetes.io/docs/concepts/workloads/pods/user-namespaces/

K3s — Basic network options: https://docs.k3s.io/networking/basic-network-options

K3s — Networking services: https://docs.k3s.io/networking/networking-services

Jenkins — Kubernetes plugin: https://plugins.jenkins.io/kubernetes/

BuildKit — Rootless mode: https://github.com/moby/buildkit/blob/master/docs/rootless.md

Argo CD — Automated synchronization: https://argo-cd.readthedocs.io/en/latest/user-guide/auto_sync/

**Private companion documents (reference system, 1 December 2026)**

*Unified K3s Installation from Scratch* — full sequential installation commands and YAML, including clean-host prerequisites, the registry manifests, Helm values, complete Jenkinsfile, Argo CD application, and proposed automation.

*Debian & openSUSE — Current System Configuration* — as-built settings, file locations, host-level rationale and remaining inspection work.

*Self-hosted CI/CD and GitOps — Unified K3s Infrastructure* — historical migration and troubleshooting runbook.

The original two-cluster installation guide is a historical source, not the design to reproduce. The actual live configuration must be inventoried before applying changes. Exact BuildKit security artifacts and secret values are intentionally not reproduced here.
