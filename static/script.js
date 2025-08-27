document.addEventListener("DOMContentLoaded", () => {
    const btn = document.getElementById("startLive");
    const output = document.getElementById("liveOutput");

    btn.addEventListener("click", () => {
        output.innerHTML = "🔄 Starting live detection...";

        // Simulate log generation every 3 seconds
        setInterval(() => {
            // Example dummy log input (you can change this logic)
            const sampleLog = {
                duration: 0, protocol_type: "tcp", service: "http", flag: "SF",
                src_bytes: 181, dst_bytes: 5450, land: 0, wrong_fragment: 0, urgent: 0,
                hot: 0, num_failed_logins: 0, logged_in: 1, num_compromised: 0,
                root_shell: 0, su_attempted: 0, num_root: 0, num_file_creations: 0,
                num_shells: 0, num_access_files: 0, num_outbound_cmds: 0,
                is_host_login: 0, is_guest_login: 0, count: 511, srv_count: 511,
                serror_rate: 0.0, srv_serror_rate: 0.0, rerror_rate: 0.0, srv_rerror_rate: 0.0,
                same_srv_rate: 1.0, diff_srv_rate: 0.0, srv_diff_host_rate: 0.0,
                dst_host_count: 255, dst_host_srv_count: 255, dst_host_same_srv_rate: 1.0,
                dst_host_diff_srv_rate: 0.0, dst_host_same_src_port_rate: 0.5,
                dst_host_srv_diff_host_rate: 0.0, dst_host_serror_rate: 0.0,
                dst_host_srv_serror_rate: 0.0, dst_host_rerror_rate: 0.0,
                dst_host_srv_rerror_rate: 0.0
            };

            fetch("/live-detect", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(sampleLog)
            })
            .then(res => res.json())
            .then(data => {
                output.innerHTML = `Latest Result: ${data.prediction}`;
            });
        }, 3000);
    });
});
