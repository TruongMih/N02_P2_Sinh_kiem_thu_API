
import { useEffect, useState } from "react";
import { api } from "../api";

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;

    async function loadDashboard() {
      try {
        setLoading(true);
        setError("");

        const result = await api.dashboard();

        if (mounted) {
          setData(result);
        }
      } catch (err) {
        if (mounted) {
          setError(
            err?.message || "Không thể tải dữ liệu tổng quan."
          );
        }
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    }

    loadDashboard();

    return () => {
      mounted = false;
    };
  }, []);

  const metrics = [
    {
      label: "Tổng số API",
      value:
        data?.totalApis ??
        data?.total_apis ??
        data?.apiCount ??
        0,
    },
    {
      label: "Tổng số ca kiểm thử",
      value:
        data?.totalTestCases ??
        data?.total_test_cases ??
        data?.testCaseCount ??
        0,
    },
    {
      label: "Kiểm thử thành công",
      value:
        data?.passed ??
        data?.passedTests ??
        data?.passed_tests ??
        0,
    },
    {
      label: "Kiểm thử thất bại",
      value:
        data?.failed ??
        data?.failedTests ??
        data?.failed_tests ??
        0,
    },
  ];

  const cardStyle = {
    background: "#ffffff",
    border: "1px solid #e5e7eb",
    borderRadius: "12px",
    padding: "20px",
  };

  const labelStyle = {
    color: "#64748b",
    fontSize: "14px",
    marginBottom: "12px",
  };

  const valueStyle = {
    color: "#111827",
    fontSize: "28px",
    fontWeight: 700,
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "24px" }}>
      <div>
        <h1 style={{ fontSize: "26px", margin: 0, color: "#111827" }}>
          Tổng quan
        </h1>
        <p style={{ color: "#64748b", marginTop: "8px" }}>
          Theo dõi tình trạng hệ thống kiểm thử API.
        </p>
      </div>

      {loading && (
        <div style={cardStyle}>
          Đang tải dữ liệu tổng quan...
        </div>
      )}

      {error && (
        <div
          style={{
            ...cardStyle,
            color: "#b91c1c",
            background: "#fef2f2",
            borderColor: "#fecaca",
          }}
        >
          {error}
        </div>
      )}

      {!loading && !error && (
        <>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))",
              gap: "16px",
            }}
          >
            {metrics.map((item) => (
              <div key={item.label} style={cardStyle}>
                <div style={labelStyle}>{item.label}</div>
                <div style={valueStyle}>{item.value}</div>
              </div>
            ))}
          </div>

          <div style={cardStyle}>
            <h2 style={{ fontSize: "18px", marginTop: 0 }}>
              Thông tin hệ thống
            </h2>

            <p style={{ color: "#64748b", marginBottom: "8px" }}>
              Hệ thống hỗ trợ sinh ca kiểm thử API từ tài liệu OpenAPI,
              thực thi kiểm thử và tổng hợp kết quả.
            </p>

            <div style={{ marginTop: "16px", color: "#475569" }}>
              <div>
                <strong>Trạng thái:</strong>{" "}
                <span style={{ color: "#16a34a" }}>Đã kết nối giao diện</span>
              </div>
            </div>
          </div>

          {data && (
            <details style={cardStyle}>
              <summary style={{ cursor: "pointer", fontWeight: 600 }}>
                Xem dữ liệu tổng quan từ backend
              </summary>
              <pre
                style={{
                  whiteSpace: "pre-wrap",
                  overflowWrap: "anywhere",
                  fontSize: "13px",
                  marginTop: "16px",
                }}
              >
                {JSON.stringify(data, null, 2)}
              </pre>
            </details>
          )}
        </>
      )}
    </div>
  );
}
