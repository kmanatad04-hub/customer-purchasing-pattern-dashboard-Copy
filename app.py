
            distribution_fig.update_layout(
                yaxis_title="Number of Records",
                xaxis_title="Customer Cluster",
                margin=dict(l=10, r=10, t=55, b=20)
            )

            st.plotly_chart(
                distribution_fig,
                use_container_width=True
            )

        with table_col:

            st.markdown("**Cluster Size Summary**")

            display_counts = cluster_counts[
                ["Cluster", "Records", "Share"]
            ].copy()

            display_counts["Share"] = (
                display_counts["Share"].map(
                    lambda value: f"{value:.1f}%"
                )
            )

            st.dataframe(
                display_counts,
                hide_index=True,
                use_container_width=True
            )

        # CLUSTER PROFILES

        st.subheader("Cluster Profiles")

        st.caption(
            "Each profile shows the most common response within "
            "a cluster. It does not mean that every record has "
            "identical answers."
        )

        for cluster_name in sorted(clustered["Cluster"].unique()):

            subset = clustered[
                clustered["Cluster"] == cluster_name
            ].copy()

            profile_rows = []

            for column in CLUSTER_COLUMNS:

                counts = subset[column].value_counts()

                top_response = counts.index[0]

                top_count = int(counts.iloc[0])

                share = top_count / len(subset) * 100

                profile_rows.append({
                    "Survey Characteristic": COLUMN_LABELS[column],
                    "Most Common Response": str(top_response),
                    "Records with this Response": (
                        f"{top_count} of {len(subset)}"
                    ),
                    "Within-Cluster Share": f"{share:.1f}%"
                })

            profile_table = pd.DataFrame(profile_rows)

            top_profile = profile_table[
                profile_table["Survey Characteristic"].isin([
                    "Age group",
                    "Occupation",
                    "Purchase frequency",
                    "Most purchased product category",
                    "Usual spending range"
                ])
            ]

            with st.expander(
                f"{cluster_name} — {len(subset)} Records",
                expanded=True
            ):
                st.markdown("**Segment Snapshot**")

                snapshot_cols = st.columns(3)

                for index, row in enumerate(
                    top_profile.itertuples(index=False)
                ):
                    with snapshot_cols[index % 3]:
                        st.markdown(f"**{row[0]}**")
                        st.write(row[1])
                        st.caption(f"{row[2]} | {row[3]}")

                st.markdown("**Complete Cluster Profile**")
                st.dataframe(
                    profile_table,
                    use_container_width=True,
                    hide_index=True
                )

    except Exception as exc:
        st.error(f"Clustering analysis failed: {exc}")
